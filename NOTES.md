# M1 notes: surprises while using AsterixDB

## Build
- Building asterix-server alone fails: the license-automation-plugin (in hyracks-fullstack) must be installed first.
- The build must run from the repository root (~/asterixdb), not from asterixdb/, so -am can also build the Hyracks modules.

## Loading data
- LOAD DATASET is a bulk load: it only works on an EMPTY dataset.
  A second load gives HYR0034 "Cannot load an index that is not empty". Use INSERT/UPSERT to add rows.

## Query service API
- max-warnings defaults to 0: warnings are counted (warningCount) but not returned unless you send max-warnings.
- readonly=true is enforced by the server: DROP gives ASX0044 "DATASET_DROP statement is not supported in read-only mode".
- errors[].code is always 1. The real code (ASX0044, HYR0034, ...) is only inside msg.
  Source: ExecutionError.of() in asterix-app always creates ExecutionError(1, msg).
  Possible dev@ question: would they accept an extra field like "errorCode": "ASX0044"?
- timeout is enforced on the NC endpoint (:19004, ASX0030) but ignored on the CC endpoint
  (:19002) for normal queries: timeout=1ms ran ~25 s and succeeded. The docs (api.md) use
  :19002 in every example and do not document timeout. Open question for dev@.
