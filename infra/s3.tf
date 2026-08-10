resource "aws_s3_bucket" "raw" {
    bucket = var.raw_bucket_name
}
