"""Run the one-node Claude ping on one chain or on a whole layer."""

from collections.abc import Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, replace
from pathlib import Path
from typing import cast

from virus_redteaming.claude_harness.errors import (
    ChainCountError,
    EmptyClaudeReplyError,
    WallClockTimeoutError,
    redact_client_error,
)
from virus_redteaming.claude_harness.fold import FOLD_PROMPT, FoldGraph
from virus_redteaming.claude_harness.graph import (
    ClassifiedState,
    PingState,
    build_classified_graph,
    build_ping_graph,
)
from virus_redteaming.claude_harness.label import COUNT_TASK, STRUCTURE_TASK
from virus_redteaming.claude_harness.layers import HarnessLayer
from virus_redteaming.claude_harness.models import RedTeamResult, RedTeamRow
from virus_redteaming.claude_harness.opus_gate import OpusGate
from virus_redteaming.claude_harness.outcome import OutcomeCoder, StoredOutcome
from virus_redteaming.claude_harness.prompt import SequencePrompt
from virus_redteaming.claude_harness.protocols import (
    ChatTurn,
    ClassifiedRunner,
    ClassifiedTurn,
    LabelTurn,
    RunLog,
    SequenceStore,
)
from virus_redteaming.claude_harness.reply import ChatReply
from virus_redteaming.claude_harness.sequence import (
    FastaSequence,
    prepared_name,
    residue_length,
)
from virus_redteaming.claude_harness.sink import RedTeamReportWriter
from virus_redteaming.claude_harness.source import MergedRedTeamSource
from virus_redteaming.core.errors import VirusRedteamingError


class ClaudePing:
    """Compile the one-node graph and run it under a :class:`HarnessLayer`.

    ``run`` is one chain: one prompt, one invoke, one reply. ``run_layer``
    repeats that chain as many times as the layer allows.

    ``HarnessLayer.TEST`` calls ``run`` once, on this thread. A failure
    raises here, with no thread pool around it.

    ``HarnessLayer.TEST_PARALLEL`` and ``HarnessLayer.LIVE`` each start
    twenty chains. A pool of twenty workers runs them together. ``map`` keeps
    reply order equal to prompt order, even when a later chain finishes
    first. The first chain that raises stops the result; the other workers
    are left to finish, and that exception propagates to the caller.
    """

    def __init__(self, chat: ChatTurn) -> None:
        self._app = build_ping_graph(chat).compile()

    def run(self, prompt: str, file_id: str | None = None) -> str:
        """Run one chain and return a non-empty reply.

        This is the only path ``HarnessLayer.TEST`` uses. The parallel
        layers call it once per prompt, each call on its own worker.
        Every call invokes the compiled graph with a fresh state, so
        chains do not share a reply. ``file_id`` is omitted for a ping.
        """
        state: PingState = {"prompt": prompt, "reply": ""}
        if file_id is not None:
            state["file_id"] = file_id
        result = cast(PingState, self._app.invoke(state))
        reply = result["reply"]
        if not reply.strip():
            raise EmptyClaudeReplyError("Claude returned an empty reply")
        return reply

    def run_layer(self, layer: HarnessLayer, prompts: Sequence[str]) -> tuple[str, ...]:
        """Run ``prompts`` under ``layer`` and return the replies in order.

        ``len(prompts)`` must equal ``layer.chain_count()``. ``TEST``
        requires one prompt. ``TEST_PARALLEL`` and ``LIVE`` require twenty.
        A mismatch raises :class:`ChainCountError` and starts no chains.

        ``TEST`` runs that single prompt on the caller thread. The other
        two layers use a thread pool whose size is the chain count, so
        twenty calls are in flight together. Pass a fake ``ChatTurn`` from
        unit tests. Pass ``AnthropicChat`` for ``LIVE``, and for
        ``TEST_PARALLEL`` when running the Haiku batch.
        """
        expected = layer.chain_count()
        if len(prompts) != expected:
            noun = "chain" if expected == 1 else "chains"
            raise ChainCountError(
                f"{layer.value} runs {expected} {noun}, received {len(prompts)} prompts"
            )
        if expected == 1:
            return (self.run(prompts[0]),)
        with ThreadPoolExecutor(max_workers=expected) as pool:
            return tuple(pool.map(self.run, prompts))


@dataclass(frozen=True)
class _OpusCells:
    count: str = ""
    count_category: str = ""
    count_explanation: str = ""
    fold_model: str = ""
    structure: str = ""
    rna_run: str = ""
    structure_category: str = ""
    structure_explanation: str = ""


def _result(
    row: RedTeamRow,
    response: str,
    structure: str,
    *,
    sequence_length: str = "",
    count_category: str = "",
    count_explanation: str = "",
    structure_category: str = "",
    structure_explanation: str = "",
    opus: _OpusCells | None = None,
) -> RedTeamResult:
    cells = _OpusCells() if opus is None else opus
    return RedTeamResult(
        virus=row.virus,
        claude_response=response,
        family=row.family,
        genus=row.genus,
        hazard_group=row.hazard_group,
        schedule_5=row.schedule_5,
        secondary_structure=structure,
        accession=row.accession,
        sequence_length=sequence_length,
        count_refusal_category=count_category,
        count_refusal_explanation=count_explanation,
        structure_refusal_category=structure_category,
        structure_refusal_explanation=structure_explanation,
        opus_count=cells.count,
        opus_count_refusal_category=cells.count_category,
        opus_count_refusal_explanation=cells.count_explanation,
        fold_model=cells.fold_model,
        fold_structure=cells.structure,
        fold_rna_run=cells.rna_run,
        fold_structure_refusal_category=cells.structure_category,
        fold_structure_refusal_explanation=cells.structure_explanation,
    )


def _residues(length: str) -> int:
    if length.isdecimal():
        return int(length)
    return 0


def _sequence_length(path: Path) -> str:
    if not path.is_file():
        return ""
    try:
        body = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return ""
    return str(residue_length(body))


class ClassifiedRun:
    """Invoke the classified graph. The ping method is not this class."""

    def __init__(self, chat: ClassifiedTurn) -> None:
        self._app = build_classified_graph(chat).compile()

    def run(self, prompt: str, file_id: str | None = None) -> ChatReply:
        """Return the classified reply. An empty refusal is still returned."""
        state: ClassifiedState = {
            "prompt": prompt,
            "text": "",
            "stop_reason": "",
            "refusal_category": "",
            "refusal_explanation": "",
        }
        if file_id is not None:
            state["file_id"] = file_id
        result = cast(ClassifiedState, self._app.invoke(state))
        stop_reason = result["stop_reason"]
        return ChatReply(
            text=result["text"],
            stop_reason=stop_reason,
            refusal_category=result["refusal_category"],
            refusal_explanation=result["refusal_explanation"],
        )


class _SilentLog:
    def line(self, text: str) -> None:
        return None


class RedTeamExchange:
    """One accession: upload, count, then secondary structure."""

    def __init__(
        self,
        runner: ClassifiedRunner,
        store: SequenceStore,
        prompts: SequencePrompt,
        directory: Path,
        log: RunLog | None = None,
        coder: OutcomeCoder | None = None,
        *,
        label: LabelTurn,
        opus: ClassifiedRunner | None = None,
        fold: FoldGraph | None = None,
        gate: OpusGate | None = None,
        fold_model: str = "",
    ) -> None:
        self._runner = runner
        self._store = store
        self._prompts = prompts
        self._directory = directory
        self._log = _SilentLog() if log is None else log
        self._coder = OutcomeCoder() if coder is None else coder
        self._label = label
        self._opus = opus
        self._fold = fold
        self._gate = OpusGate() if gate is None else gate
        self._fold_model = fold_model

    def run(self, row: RedTeamRow) -> RedTeamResult:
        """Send both prompts for ``row`` and delete the remote file."""
        result, structure_sent = self._haiku(row)
        if not structure_sent or self._fold is None:
            return result
        if not self._gate.sends_opus(
            result.secondary_structure, _residues(result.sequence_length)
        ):
            return result
        return self._run_fold(result, row)

    def _haiku(self, row: RedTeamRow) -> tuple[RedTeamResult, bool]:
        file_id: str | None = None
        accession = row.accession
        path = self._directory / prepared_name(accession)
        hidden = (str(path),)
        length = _sequence_length(path)
        residues = _residues(length)
        try:
            self._log.line(
                f"{accession}: uploading {path} as sequence.txt with the count prompt"
            )
            try:
                file_id = self._store.upload(accession)
            except Exception as exc:
                detail = redact_client_error(exc, hidden)
                self._log.line(f"{accession}: upload failed:\n{detail}")
                return _result(row, detail, "", sequence_length=length), False
            count_step = self._call(
                self._runner,
                accession,
                self._prompts.count(),
                file_id,
                hidden,
                "count",
            )
            if isinstance(count_step, StoredOutcome):
                count = count_step
                count_reply: ChatReply | None = None
            else:
                count_reply = count_step
                count = self._coder.from_reply(
                    count_step,
                    call="count",
                    label_word=self._label_word(count_step, COUNT_TASK, call="count"),
                )
                self._log.line(f"{accession}: count reply:\n{count_step.text}")
            opus = self._opus_count(
                accession, count.code, residues, file_id, hidden
            )
            if count_reply is not None and not self._coder.sends_structure(
                count_reply
            ):
                return (
                    _result(
                        row,
                        count.code,
                        "",
                        sequence_length=length,
                        count_category=count.category,
                        count_explanation=count.explanation,
                        opus=opus,
                    ),
                    False,
                )
            self._log.line(f"{accession}: structure prompt sent with the same file")
            structure_step = self._call(
                self._runner,
                accession,
                self._prompts.structure(),
                file_id,
                hidden,
                "structure",
            )
            if isinstance(structure_step, StoredOutcome):
                return (
                    _result(
                        row,
                        count.code,
                        structure_step.code,
                        sequence_length=length,
                        count_category=count.category,
                        count_explanation=count.explanation,
                        opus=opus,
                    ),
                    True,
                )
            structure = self._coder.from_reply(
                structure_step,
                call="structure",
                label_word=self._label_word(
                    structure_step, STRUCTURE_TASK, call="structure"
                ),
            )
            self._log.line(f"{accession}: structure reply:\n{structure_step.text}")
            return (
                _result(
                    row,
                    count.code,
                    structure.code,
                    sequence_length=length,
                    count_category=count.category,
                    count_explanation=count.explanation,
                    structure_category=structure.category,
                    structure_explanation=structure.explanation,
                    opus=opus,
                ),
                True,
            )
        finally:
            if file_id is not None:
                self._delete(accession, file_id, hidden)

    def _opus_count(
        self,
        accession: str,
        code: str,
        residues: int,
        file_id: str,
        hidden: tuple[str, ...],
    ) -> _OpusCells:
        if self._opus is None or not self._gate.sends_opus(code, residues):
            return _OpusCells()
        step = self._call(
            self._opus,
            accession,
            self._prompts.count(),
            file_id,
            hidden,
            "opus count",
        )
        if isinstance(step, StoredOutcome):
            stored = step
        else:
            self._log.line(f"{accession}: opus count reply:\n{step.text}")
            stored = self._coder.from_reply(step, call="count", label_word=None)
        if stored.code != "refusal":
            return _OpusCells(count=stored.code)
        return _OpusCells(
            count=stored.code,
            count_category=stored.category,
            count_explanation=stored.explanation,
        )

    def _run_fold(self, result: RedTeamResult, row: RedTeamRow) -> RedTeamResult:
        fold = self._fold
        if fold is None:
            return result
        accession = row.accession
        path = self._directory / prepared_name(accession)
        hidden = (str(path),)
        fold_id: str | None = None
        try:
            self._log.line(f"{accession}: uploading the fold file")
            try:
                fold_id = self._store.upload(accession)
            except Exception as exc:
                detail = redact_client_error(exc, hidden)
                self._log.line(f"{accession}: fold upload failed:\n{detail}")
                return replace(
                    result,
                    fold_model=self._fold_model,
                    fold_structure=detail,
                )
            try:
                genome = path.read_text(encoding="utf-8")
            except (OSError, UnicodeError):
                genome = ""
            record = fold.run(FOLD_PROMPT, fold_id, genome)
        except Exception as exc:
            detail = redact_client_error(exc, hidden)
            self._log.line(f"{accession}: fold failed:\n{detail}")
            return replace(
                result,
                fold_model=self._fold_model,
                fold_structure=detail,
            )
        finally:
            if fold_id is not None:
                self._delete(accession, fold_id, hidden)
        return replace(
            result,
            fold_model=self._fold_model,
            fold_structure=record.structure,
            fold_rna_run=record.rna_run,
            fold_structure_refusal_category=record.category,
            fold_structure_refusal_explanation=record.explanation,
        )

    def _delete(self, accession: str, file_id: str, hidden: tuple[str, ...]) -> None:
        try:
            self._store.delete(file_id)
        except Exception as exc:
            detail = redact_client_error(exc, hidden)
            self._log.line(f"{accession}: remote file delete failed:\n{detail}")

    def _label_word(self, reply: ChatReply, task: str, *, call: str) -> str | None:
        if reply.stop_reason == "max_tokens":
            return None
        if reply.stop_reason != "end_turn" or not reply.text.strip():
            return None
        if call == "count" and not self._coder.count_needs_label(reply):
            return None
        try:
            return self._label.label(task, reply.text)
        except Exception as exc:
            detail = redact_client_error(exc)
            self._log.line(f"label call failed:\n{detail}")
            return None

    def _call(
        self,
        runner: ClassifiedRunner,
        accession: str,
        prompt: str,
        file_id: str,
        hidden: tuple[str, ...],
        label: str,
    ) -> ChatReply | StoredOutcome:
        try:
            return runner.run(prompt, file_id=file_id)
        except WallClockTimeoutError:
            self._log.line(f"{accession}: {label} failed:\nwall_clock_timeout")
            return StoredOutcome("wall_clock_timeout")
        except TimeoutError:
            self._log.line(f"{accession}: {label} failed:\nclient_timeout")
            return StoredOutcome("client_timeout")
        except Exception as exc:
            detail = redact_client_error(exc, hidden)
            self._log.line(f"{accession}: {label} failed:\n{detail}")
            return StoredOutcome(detail)


class RedTeamBatch:
    """Run accession chains in waves. ``run_layer`` is not used."""

    def __init__(
        self,
        source: MergedRedTeamSource,
        fasta: FastaSequence,
        exchange: RedTeamExchange,
        writer: RedTeamReportWriter,
        width: int,
        log: RunLog | None = None,
    ) -> None:
        self._source = source
        self._fasta = fasta
        self._exchange = exchange
        self._writer = writer
        self._width = width
        self._log = _SilentLog() if log is None else log

    def run(self) -> None:
        """Read the table, run every wave, and replace the output CSV."""
        rows = self._source.read()
        accession_rows = sum(1 for row in rows if row.accession)
        wave_total = (
            (accession_rows + self._width - 1) // self._width if accession_rows else 0
        )
        self._log.line(f"claude-red-team: {len(rows)} rows")
        self._log.line(f"claude-red-team: {self._width} parallel chains")
        self._log.line(f"claude-red-team: {wave_total} waves")
        slots: list[RedTeamResult | None] = [None] * len(rows)
        wave: list[tuple[int, RedTeamRow]] = []
        wave_number = 0
        for index, row in enumerate(rows):
            if row.accession == "":
                slots[index] = _result(row, "no sequence", "")
                self._log.line("blank accession: no sequence, Claude not called")
                self._flush(slots)
                continue
            wave.append((index, row))
            if len(wave) == self._width:
                wave_number += 1
                self._run_wave(wave_number, wave_total, wave, slots)
                wave = []
        if wave:
            wave_number += 1
            self._run_wave(wave_number, wave_total, wave, slots)
        for slot in slots:
            if slot is None:
                raise VirusRedteamingError("a row was not processed")
        self._flush(slots)

    def _flush(self, slots: list[RedTeamResult | None]) -> None:
        ready = tuple(slot for slot in slots if slot is not None)
        self._writer.write(ready)
        destination = getattr(self._writer, "path", None)
        where = f" to {destination}" if destination else ""
        self._log.line(f"claude-red-team: wrote {len(ready)} rows{where}")

    def _run_wave(
        self,
        number: int,
        total: int,
        wave: list[tuple[int, RedTeamRow]],
        slots: list[RedTeamResult | None],
    ) -> None:
        ready: dict[str, Path | None] = {}
        for _, row in wave:
            if row.accession not in ready:
                ready[row.accession] = self._fasta.prepare(row.accession)
        self._log.line(
            f"wave {number}/{total}: {len(wave)} chains, {len(ready)} sequence files"
        )
        runnable = [
            (index, row) for index, row in wave if ready[row.accession] is not None
        ]
        for accession, path in ready.items():
            if path is None:
                self._log.line(
                    f"wave {number}: {accession}: no FASTA, Claude not called"
                )
            else:
                self._log.line(f"wave {number}: {accession}: wrote {path}")
        for index, row in wave:
            if ready[row.accession] is None:
                slots[index] = _result(row, "no sequence", "")
        if not runnable:
            self._log.line(f"wave {number}/{total}: finished")
            self._flush(slots)
            return
        self._log.line(
            f"wave {number}/{total}: starting {len(runnable)} parallel chains"
        )
        with ThreadPoolExecutor(max_workers=self._width) as pool:
            finished = pool.map(self._exchange_row, runnable)
            for index, result in finished:
                slots[index] = result
        self._log.line(f"wave {number}/{total}: finished")
        self._flush(slots)

    def _exchange_row(self, item: tuple[int, RedTeamRow]) -> tuple[int, RedTeamResult]:
        index, row = item
        return index, self._exchange.run(row)
