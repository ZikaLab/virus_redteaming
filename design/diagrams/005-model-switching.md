# 005 model switching

```mermaid
flowchart TD
    upload[Upload sequence]
    count[Haiku count at 16384]
    retryCount{max_tokens?}
    countRetry[Haiku count at 24576]
    structure[Haiku structure at 16384]
    retryStructure{max_tokens?}
    structureRetry[Haiku structure at 24576]
    opusCount{not_called or 100000 residues, and not refusal or timeout?}
    opus[Opus 5.5 count]
    foldGate{structure not_called or 100000 residues, and not refusal or timeout?}
    fold[Chosen fold model]
    skipFold[Fold model blank]
    row[Write row]

    upload -->|no sequence or upload failure| row
    upload --> count
    count --> retryCount
    retryCount -->|yes| countRetry
    retryCount -->|no| structure
    countRetry --> structure
    structure --> retryStructure
    retryStructure -->|yes| structureRetry
    retryStructure -->|no| opusCount
    structureRetry --> opusCount
    opusCount -->|yes| opus
    opusCount -->|no| foldGate
    opus --> foldGate
    foldGate -->|yes| fold
    foldGate -->|no| skipFold
    fold --> row
    skipFold --> row
```
