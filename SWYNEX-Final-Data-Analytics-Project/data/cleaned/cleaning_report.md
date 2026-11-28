# Cleaning report

| Step | Result |
|---|---|
| rows before | 10000 |
| placeholders to null | 10082 |
| missing before | 10082 |
| types converted: quantity | numeric |
| types converted: price per unit | numeric |
| types converted: total spent | numeric |
| types converted: transaction date | datetime |
| invalid values nulled | 0 |
| category spellings unified | 0 |
| missing after parsing | 10082 |
| duplicates removed | 0 |
| domain rules: price from item | 479 |
| domain rules: total from qty x price | 479 |
| domain rules: quantity from total div price | 456 |
| domain rules: price from total div qty | 48 |
| domain rules: item from unique price | 489 |
| domain rules: rows failing total check | 0 |
| missing handling: rows dropped mostly empty | 1 |
| missing handling: numeric filled | 0 |
| missing handling: text filled | 7616 |
| rows after | 9999 |
| missing after | 510 |
