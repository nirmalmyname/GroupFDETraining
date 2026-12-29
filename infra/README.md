# infra/

Infrastructure as code (Sprint 4, increment 4.6) - pick **AWS CDK** or **Terraform** and record
the decision in `docs/03-options/`.

Planned stacks (see Appendix A of the brief):
- S3 buckets (SOPs, confirmations, settlement batch drop/response) with KMS
- Bedrock Knowledge Base + vector store
- AgentCore Runtime / Gateway for the agent and MCP tools
- API Gateway, Step Functions (end-of-day batch), EventBridge, SQS + DLQ
- One least-privilege IAM role per tool / agent, Secrets Manager
- Budgets and cost alarms (Sprint 1), CloudWatch dashboards and alarms
