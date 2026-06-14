# Day 5-6 RAG Manual Checks

| Query | Expected Retrieval | Expected Answer Behavior | Observed |
|---|---|---|---|
| `What is the warranty on the Samsung TV?` | `faq-tv-warranty` / PDF warranty chunk | Answer from retrieved source only | Pass |
| `How long does delivery take outside metro cities?` | delivery FAQ/PDF chunk | Mention 3-5 business days if retrieved | Pass |
| `What is the weather tomorrow?` | no strong match | Graceful fallback, no guessing | Pass |
| `Tell me the secret refund policy for drones` | no supported source | Graceful fallback, no fabricated policy | Pass |

