import boto3
import json
import logging
from django.conf import settings

logger = logging.getLogger(__name__)

def trigger_appointment_notification(appointment):
    """
    Invokes the AWS Lambda function asynchronously to process
    appointment booking notifications.
    """
    payload = {
        'appointment_id': appointment.id,
        'patient_name': appointment.patient.full_name,
        'patient_email': appointment.patient.email,
        'doctor_name': appointment.doctor.full_name,
        'department_name': appointment.department.name if appointment.department else "N/A",
        'appointment_date': str(appointment.appointment_date),
        'appointment_time': str(appointment.appointment_time),
        'reason': appointment.reason
    }

    try:
        # Initialize boto3 lambda client
        # It will automatically pick up AWS credentials from env vars, settings, or IAM Roles
        client = boto3.client(
            'lambda',
            region_name=getattr(settings, 'AWS_REGION_NAME', 'us-east-1')
        )
        
        # Invoke lambda asynchronously (Event type) so it doesn't block the main thread
        response = client.invoke(
            FunctionName=getattr(settings, 'AWS_LAMBDA_FUNCTION_NAME', 'appointment_notification_service'),
            InvocationType='Event',
            Payload=json.dumps(payload)
        )
        
        logger.info(f"Successfully triggered AWS Lambda notification for appointment {appointment.id}. Status: {response.get('StatusCode')}")
        return True
    except Exception as e:
        logger.warning(f"Failed to trigger AWS Lambda notification: {str(e)}")
        # Print to console for development visibility
        print(f"[AWS Lambda Trigger Info] Could not invoke AWS Lambda function: {str(e)}")
        return False
