# Evaluation sheet

Use one PDF. Write 20-30 questions: ~12 answerable directly, ~6 needing several parts of the PDF,
and ~8 that are NOT in the PDF. Run each one and fill the table.

| # | Question | Type (direct / multi-part / not-in-PDF) | Expected answer | Correct? (Y/N) | Page cited correct? | Time (s) | Best score |
|---|----------|------------------------------------------|-----------------|----------------|---------------------|----------|------------|
| 1 |          |                                          |                 |                |                     |          |            |
| 2 |          |                                          |                 |                |                     |          |            |

## Results to report

- Answer accuracy = correct answers / answerable questions
- Correct "not found" rate = not-in-PDF questions that returned "not available" / all not-in-PDF questions
- Average response time
- 👍 vs 👎 count (shown in the app sidebar)

## Picking the similarity threshold

Look at the "Best score" column: note the lowest score among answerable questions and the highest score
among not-in-PDF questions. Set `SIMILARITY_THRESHOLD` in `config.py` between the two.
