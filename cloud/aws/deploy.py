#!/usr/bin/env python3
"""
AWS deployment script for OSINT Visual SAT.
Supports ECS, Lambda, and EC2 deployments.
"""

import json
import boto3
import os
import sys
from pathlib import Path
from typing import Dict, Any, Optional

class AWSDeployer:
    """AWS deployment manager."""
    
    def __init__(self, region: str = 'us-east-1'):
        self.region = region
        self.session = boto3.Session()
        self.ecs = self.session.client('ecs', region_name=region)
        self.ec2 = self.session.client('ec2', region_name=region)
        self.lambda_client = self.session.client('lambda', region_name=region)
        self.ecr = self.session.client('ecr', region_name=region)
        self.iam = self.session.client('iam', region_name=region)
        
    def deploy_ecs(self, cluster_name: str = 'osint-cluster') -> bool:
        """Deploy to AWS ECS."""
        try:
            print(f"🚀 Deploying to ECS cluster: {cluster_name}")
            
            # Create cluster if it doesn't exist
            self._create_ecs_cluster(cluster_name)
            
            # Build and push Docker image
            image_uri = self._build_and_push_image()
            
            # Create task definition
            task_def_arn = self._create_task_definition(image_uri)
            
            # Create service
            service_arn = self._create_ecs_service(cluster_name, task_def_arn)
            
            print(f"✅ ECS deployment completed: {service_arn}")
            return True
            
        except Exception as e:
            print(f"❌ ECS deployment failed: {e}")
            return False
    
    def deploy_lambda(self) -> bool:
        """Deploy as AWS Lambda function."""
        try:
            print("🚀 Deploying to AWS Lambda")
            
            # Create deployment package
            zip_path = self._create_lambda_package()
            
            # Create Lambda function
            function_arn = self._create_lambda_function(zip_path)
            
            # Create API Gateway
            api_url = self._create_api_gateway(function_arn)
            
            print(f"✅ Lambda deployment completed: {api_url}")
            return True
            
        except Exception as e:
            print(f"❌ Lambda deployment failed: {e}")
            return False
    
    def deploy_ec2(self, instance_type: str = 't3.medium') -> bool:
        """Deploy to EC2 instance."""
        try:
            print(f"🚀 Deploying to EC2 instance: {instance_type}")
            
            # Create security group
            sg_id = self._create_security_group()
            
            # Launch instance
            instance_id = self._launch_ec2_instance(instance_type, sg_id)
            
            # Install and configure
            self._configure_ec2_instance(instance_id)
            
            print(f"✅ EC2 deployment completed: {instance_id}")
            return True
            
        except Exception as e:
            print(f"❌ EC2 deployment failed: {e}")
            return False
    
    def _create_ecs_cluster(self, cluster_name: str) -> str:
        """Create ECS cluster."""
        try:
            response = self.ecs.create_cluster(clusterName=cluster_name)
            return response['cluster']['clusterArn']
        except self.ecs.exceptions.ClusterAlreadyExistsException:
            print(f"ℹ️  Cluster {cluster_name} already exists")
            return cluster_name
    
    def _build_and_push_image(self) -> str:
        """Build and push Docker image to ECR."""
        import subprocess
        
        # Create ECR repository
        repo_name = 'osint-visual-sat'
        try:
            self.ecr.create_repository(repositoryName=repo_name)
        except self.ecr.exceptions.RepositoryAlreadyExistsException:
            pass
        
        # Get ECR login
        token = self.ecr.get_authorization_token()
        username, password = token['authorizationData'][0]['authorizationToken'].split(':')
        registry = token['authorizationData'][0]['proxyEndpoint']
        
        # Build and push
        image_uri = f"{registry.replace('https://', '')}/{repo_name}:latest"
        
        commands = [
            f"docker build -t {repo_name} .",
            f"docker tag {repo_name}:latest {image_uri}",
            f"docker login -u {username} -p {password} {registry}",
            f"docker push {image_uri}"
        ]
        
        for cmd in commands:
            subprocess.run(cmd, shell=True, check=True)
        
        return image_uri
    
    def _create_task_definition(self, image_uri: str) -> str:
        """Create ECS task definition."""
        task_def = {
            "family": "osint-task",
            "networkMode": "awsvpc",
            "requiresCompatibilities": ["FARGATE"],
            "cpu": "1024",
            "memory": "2048",
            "executionRoleArn": self._get_execution_role(),
            "containerDefinitions": [
                {
                    "name": "osint-container",
                    "image": image_uri,
                    "portMappings": [{"containerPort": 8000}],
                    "logConfiguration": {
                        "logDriver": "awslogs",
                        "options": {
                            "awslogs-group": "/ecs/osint-task",
                            "awslogs-region": self.region,
                            "awslogs-stream-prefix": "ecs"
                        }
                    }
                }
            ]
        }
        
        response = self.ecs.register_task_definition(**task_def)
        return response['taskDefinition']['taskDefinitionArn']
    
    def _create_ecs_service(self, cluster_name: str, task_def_arn: str) -> str:
        """Create ECS service."""
        service_def = {
            "serviceName": "osint-service",
            "cluster": cluster_name,
            "taskDefinition": task_def_arn,
            "desiredCount": 1,
            "launchType": "FARGATE",
            "networkConfiguration": {
                "awsvpcConfiguration": {
                    "subnets": self._get_subnets(),
                    "securityGroups": [self._create_security_group()],
                    "assignPublicIp": "ENABLED"
                }
            }
        }
        
        response = self.ecs.create_service(**service_def)
        return response['service']['serviceArn']
    
    def _create_lambda_package(self) -> str:
        """Create Lambda deployment package."""
        import zipfile
        import tempfile
        
        zip_path = tempfile.mktemp(suffix='.zip')
        
        with zipfile.ZipFile(zip_path, 'w') as zf:
            # Add Python files
            for py_file in ['osint.py', 'config.py', 'core.py', 'temporal.py']:
                if Path(py_file).exists():
                    zf.write(py_file)
            
            # Add config
            if Path('config.json').exists():
                zf.write('config.json')
            
            # Add Lambda handler
            zf.writestr('lambda_handler.py', '''
import json
from osint import quick_analysis

def lambda_handler(event, context):
    try:
        # Handle API Gateway event
        if 'body' in event:
            body = json.loads(event['body'])
            image_path = body.get('image_path')
        else:
            image_path = event.get('image_path')
        
        if not image_path:
            return {
                'statusCode': 400,
                'body': json.dumps({'error': 'No image_path provided'})
            }
        
        result = quick_analysis(image_path)
        
        return {
            'statusCode': 200,
            'body': json.dumps(result)
        }
    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }
            ''')
        
        return zip_path
    
    def _create_lambda_function(self, zip_path: str) -> str:
        """Create Lambda function."""
        with open(zip_path, 'rb') as f:
            zip_content = f.read()
        
        function_config = {
            'FunctionName': 'osint-visual-sat',
            'Runtime': 'python3.11',
            'Role': self._get_lambda_role(),
            'Handler': 'lambda_handler.lambda_handler',
            'Code': {'ZipFile': zip_content},
            'Timeout': 300,
            'MemorySize': 1024
        }
        
        try:
            response = self.lambda_client.create_function(**function_config)
        except self.lambda_client.exceptions.ResourceConflictException:
            response = self.lambda_client.update_function_code(
                FunctionName='osint-visual-sat',
                ZipFile=zip_content
            )
        
        return response['FunctionArn']
    
    def _get_execution_role(self) -> str:
        """Get or create ECS execution role."""
        role_name = 'ecsTaskExecutionRole'
        try:
            response = self.iam.get_role(RoleName=role_name)
            return response['Role']['Arn']
        except self.iam.exceptions.NoSuchEntityException:
            # Create role if it doesn't exist
            trust_policy = {
                "Version": "2012-10-17",
                "Statement": [
                    {
                        "Effect": "Allow",
                        "Principal": {"Service": "ecs-tasks.amazonaws.com"},
                        "Action": "sts:AssumeRole"
                    }
                ]
            }
            
            response = self.iam.create_role(
                RoleName=role_name,
                AssumeRolePolicyDocument=json.dumps(trust_policy)
            )
            
            # Attach policy
            self.iam.attach_role_policy(
                RoleName=role_name,
                PolicyArn='arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy'
            )
            
            return response['Role']['Arn']
    
    def _get_lambda_role(self) -> str:
        """Get or create Lambda execution role."""
        # Similar to _get_execution_role but for Lambda
        # Implementation would be similar but with Lambda trust policy
        return "arn:aws:iam::123456789012:role/lambda-execution-role"  # Placeholder
    
    def _get_subnets(self) -> list:
        """Get default VPC subnets."""
        response = self.ec2.describe_subnets()
        return [subnet['SubnetId'] for subnet in response['Subnets'][:2]]
    
    def _create_security_group(self) -> str:
        """Create security group."""
        # Implementation for creating security group
        return "sg-12345678"  # Placeholder

def main():
    """Main deployment function."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Deploy OSINT Visual SAT to AWS')
    parser.add_argument('--service', choices=['ecs', 'lambda', 'ec2'], required=True)
    parser.add_argument('--region', default='us-east-1')
    
    args = parser.parse_args()
    
    deployer = AWSDeployer(args.region)
    
    if args.service == 'ecs':
        success = deployer.deploy_ecs()
    elif args.service == 'lambda':
        success = deployer.deploy_lambda()
    elif args.service == 'ec2':
        success = deployer.deploy_ec2()
    
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
