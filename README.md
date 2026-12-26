# Device software intern task

## Run
python place_notes.py downloads.json demo_notes

## Test
python -m unittest -v

## Design choices
- Strip path separators and Unicode control characters.
- Split at the final dot, except leading-dot names.
- Use casefolded lookup and ordered numbered suffixes.
- Reuse only byte-identical regular files.
- Write to a same-directory temporary file and publish with os.replace.

## Status
All requested parts are implemented. The disk-space warning needs a nearly full filesystem to exercise.

## Known limitation
Unicode casefolding approximates FAT32 name matching; exact rules can differ. Concurrent writers are not locked; serialize downloads to one folder.

## AI and outside code
AI assistance: OpenAI Codex drafted and reviewed implementation and tests. No outside code was copied. I checked sample naming/actions, direct-child paths, and cleanup after failed replacement.
