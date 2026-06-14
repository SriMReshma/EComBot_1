# Day 7 LiteLLM Routing Manual Checks

| Input | Expected Route Hint | Fallback Expected |
|---|---|---|
| `What is the warranty on the Samsung TV?` | `fast-faq` | No |
| `Cancel my order ORD-002` | `deep-support` | No |
| `simulate primary timeout where is ORD-001?` | fallback model | Yes |

