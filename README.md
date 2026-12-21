# Personalized Run Platform

Your personal AI running coach. Set a running goal and get a plan built around your schedule, your progress and the weather, so you actually reach it.

1. **Set a goal**: "10K under 50 minutes by March 5", plus the days you can run.
2. **Log your runs**: distance, time, heart rate and how hard it felt.
3. **Plan my week**: the coach reads your goal, your last 4 weeks and the 7-day forecast, then builds a week you can actually do. Add a note like "traveling Thursday" or "legs feel heavy" and it adapts.

Every message is checked by a guardrail on the way in and on the way out, and the app shows you each step the coach took.

## How it works

```
Browser (React)  ──►  Lambda Function URL  ──►  Bedrock Guardrail (check note)
                                           ──►  Claude on Amazon Bedrock  ⇄  tools: goal · runs · weather
                                           ──►  Bedrock Guardrail (check reply)
                                           ──►  DynamoDB (goal, runs, plan)
```

- **Claude on Amazon Bedrock** (Messages API through `bedrock-mantle`) plans the week with tool use. The plan comes back through a strict-schema tool, so the app always gets valid JSON.
- **Amazon Bedrock Guardrails** filter prompts: a prompt-attack filter, denied topics (medical diagnosis, off-topic), PII masking. The policy is code in [`template.yaml`](template.yaml).
- **Deterministic numbers**: weekly km, pace and days left are computed in Python, never by the model.
- **AWS SAM** deploys everything: guardrail, DynamoDB table, Lambda and its URL.

## Quick start

```bash
make install && make seed
make dev-api     # terminal 1: API on :8787
make dev-web     # terminal 2: open http://localhost:3000
```

Deploy to AWS: `make build && sam deploy --guided`. Details in [docs/aws-setup.md](docs/aws-setup.md).

## Docs

- [Architecture and design decisions](docs/architecture.md)
- [AWS setup and deploy](docs/aws-setup.md)
- [Web client: stack and patterns](docs/web-client.md)
