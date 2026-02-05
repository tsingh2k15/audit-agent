provider "aws" {
  region = "us-gov-east-1"
}

resource "aws_bedrockagent_agent" "audit_agent" {
  agent_name              = "audit-compliance-core"
  agent_resource_role_arn = aws_iam_role.bedrock_agent_role.arn
  foundation_model        = ""
  instruction             = ""
}