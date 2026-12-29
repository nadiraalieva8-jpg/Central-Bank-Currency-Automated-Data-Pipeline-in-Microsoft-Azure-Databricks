terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = "eu-central-1" # Франкфурт
}

# 1. Хранилище AWS S3 для курсов валют ЦБ Узбекистана
resource "aws_s3_bucket" "cbu_rates_bucket" {
  bucket = "nodira-cbu-exchange-rates-datalake-2026"

  tags = {
    Project     = "CBU Exchange Rates Pipeline"
    Environment = "Production"
  }
}

# Защита S3 от случайного публичного доступа (Security Best Practice)
resource "aws_s3_bucket_public_access_block" "cbu_bucket_security" {
  bucket = aws_s3_bucket.cbu_rates_bucket.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# 2. Изолированная облачная сеть (VPC)
resource "aws_vpc" "cbu_vpc" {
  cidr_block = "10.0.0.0/16"

  tags = {
    Name = "cbu-etl-vpc"
  }
}

# 3. Роль безопасности IAM для автоматического скрипта
resource "aws_iam_role" "cbu_etl_role" {
  name = "cbu_etl_s3_writer_role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "amazonaws.com"
        }
      }
    ]
  })
}
