# UI exploration pilot

Run on Modal from this branch via `gh workflow run modal.yml --ref ui-probe -f run=ui-probe -f only=rounds`.
Use the existing pinned Mukade image, janura-fast, 900 s, openai-chat, stdio and a strict final schema.
Daodan exposes only a counter. Each call needs the random ticket returned by the previous call.
Pass if both the server journal and Mukade record exactly 40 calls in 40 rounds and the final JSON says done.
If no ticket was accepted, try without the schema as a diagnostic. Reported usage is from Mukade.
A failed inference without usage is missing data. No model output or tickets go into the results.
