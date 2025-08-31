import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from typing import List, Optional, Dict, Any
import logging
from pathlib import Path

from app.core.config import settings

logger = logging.getLogger(__name__)


class EmailService:
    """Service for sending emails via SMTP"""
    
    def __init__(self):
        self.smtp_server = settings.SMTP_HOST
        self.smtp_port = settings.SMTP_PORT
        self.smtp_username = settings.SMTP_USER
        self.smtp_password = settings.SMTP_PASSWORD
        self.use_tls = settings.SMTP_TLS
        self.use_ssl = settings.SMTP_SSL
        self.from_email = settings.EMAILS_FROM_EMAIL
        self.from_name = settings.EMAILS_FROM_NAME
    
    def _create_smtp_connection(self) -> smtplib.SMTP:
        """Create and configure SMTP connection"""
        try:
            if self.use_ssl:
                context = ssl.create_default_context()
                server = smtplib.SMTP_SSL(self.smtp_server, self.smtp_port, context=context)
            else:
                server = smtplib.SMTP(self.smtp_server, self.smtp_port)
                if self.use_tls:
                    context = ssl.create_default_context()
                    server.starttls(context=context)
            
            if self.smtp_username and self.smtp_password:
                server.login(self.smtp_username, self.smtp_password)
            
            return server
        except Exception as e:
            logger.error(f"Failed to create SMTP connection: {str(e)}")
            raise
    
    def send_email(
        self,
        to_email: str,
        subject: str,
        body: str,
        from_email: Optional[str] = None,
        from_name: Optional[str] = None,
        reply_to: Optional[str] = None,
        cc: Optional[List[str]] = None,
        bcc: Optional[List[str]] = None,
        attachments: Optional[List[Dict[str, Any]]] = None,
        is_html: bool = True,
        headers: Optional[Dict[str, str]] = None
    ) -> bool:
        """Send a single email"""
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            
            # Set headers
            msg['Subject'] = subject
            msg['To'] = to_email
            
            sender_email = from_email or self.from_email
            sender_name = from_name or self.from_name
            
            if sender_name:
                msg['From'] = f"{sender_name} <{sender_email}>"
            else:
                msg['From'] = sender_email
            
            if reply_to:
                msg['Reply-To'] = reply_to
            
            if cc:
                msg['Cc'] = ', '.join(cc)
            
            # Add custom headers
            if headers:
                for key, value in headers.items():
                    msg[key] = value
            
            # Add tracking headers
            msg['X-Mailer'] = 'MailCourier Python'
            msg['List-Unsubscribe'] = f'<{settings.BASE_URL}/unsubscribe>'
            
            # Add body
            if is_html:
                msg.attach(MIMEText(body, 'html'))
            else:
                msg.attach(MIMEText(body, 'plain'))
            
            # Add attachments
            if attachments:
                for attachment in attachments:
                    self._add_attachment(msg, attachment)
            
            # Send email
            with self._create_smtp_connection() as server:
                recipients = [to_email]
                if cc:
                    recipients.extend(cc)
                if bcc:
                    recipients.extend(bcc)
                
                server.send_message(msg, to_addrs=recipients)
            
            logger.info(f"Email sent successfully to {to_email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email to {to_email}: {str(e)}")
            return False
    
    def send_bulk_emails(
        self,
        emails: List[Dict[str, Any]],
        batch_size: int = 50
    ) -> Dict[str, Any]:
        """Send multiple emails in batches"""
        sent_count = 0
        failed_count = 0
        failed_emails = []
        
        try:
            with self._create_smtp_connection() as server:
                for i in range(0, len(emails), batch_size):
                    batch = emails[i:i + batch_size]
                    
                    for email_data in batch:
                        try:
                            # Create message for each email
                            msg = self._create_message(email_data)
                            
                            # Send email
                            recipients = [email_data['to_email']]
                            if email_data.get('cc'):
                                recipients.extend(email_data['cc'])
                            if email_data.get('bcc'):
                                recipients.extend(email_data['bcc'])
                            
                            server.send_message(msg, to_addrs=recipients)
                            sent_count += 1
                            
                        except Exception as e:
                            failed_count += 1
                            failed_emails.append({
                                'email': email_data['to_email'],
                                'error': str(e)
                            })
                            logger.error(f"Failed to send email to {email_data['to_email']}: {str(e)}")
        
        except Exception as e:
            logger.error(f"SMTP connection failed during bulk send: {str(e)}")
            return {
                'sent': 0,
                'failed': len(emails),
                'failed_emails': [{'email': email['to_email'], 'error': str(e)} for email in emails]
            }
        
        return {
            'sent': sent_count,
            'failed': failed_count,
            'failed_emails': failed_emails
        }
    
    def _create_message(self, email_data: Dict[str, Any]) -> MIMEMultipart:
        """Create email message from data"""
        msg = MIMEMultipart('alternative')
        
        # Set headers
        msg['Subject'] = email_data['subject']
        msg['To'] = email_data['to_email']
        
        sender_email = email_data.get('from_email', self.from_email)
        sender_name = email_data.get('from_name', self.from_name)
        
        if sender_name:
            msg['From'] = f"{sender_name} <{sender_email}>"
        else:
            msg['From'] = sender_email
        
        if email_data.get('reply_to'):
            msg['Reply-To'] = email_data['reply_to']
        
        if email_data.get('cc'):
            msg['Cc'] = ', '.join(email_data['cc'])
        
        # Add custom headers
        if email_data.get('headers'):
            for key, value in email_data['headers'].items():
                msg[key] = value
        
        # Add tracking headers
        msg['X-Mailer'] = 'MailCourier Python'
        msg['List-Unsubscribe'] = f'<{settings.BASE_URL}/unsubscribe>'
        
        # Add subscriber-specific headers if available
        if email_data.get('subscriber_uuid'):
            msg['X-Subscriber-UUID'] = email_data['subscriber_uuid']
        
        if email_data.get('campaign_uuid'):
            msg['X-Campaign-UUID'] = email_data['campaign_uuid']
        
        # Add body
        is_html = email_data.get('is_html', True)
        if is_html:
            msg.attach(MIMEText(email_data['body'], 'html'))
        else:
            msg.attach(MIMEText(email_data['body'], 'plain'))
        
        # Add attachments
        if email_data.get('attachments'):
            for attachment in email_data['attachments']:
                self._add_attachment(msg, attachment)
        
        return msg
    
    def _add_attachment(self, msg: MIMEMultipart, attachment: Dict[str, Any]) -> None:
        """Add attachment to email message"""
        try:
            if 'file_path' in attachment:
                # File attachment
                file_path = Path(attachment['file_path'])
                if file_path.exists():
                    with open(file_path, 'rb') as f:
                        part = MIMEBase('application', 'octet-stream')
                        part.set_payload(f.read())
                    
                    encoders.encode_base64(part)
                    part.add_header(
                        'Content-Disposition',
                        f'attachment; filename= {attachment.get("filename", file_path.name)}'
                    )
                    msg.attach(part)
            
            elif 'content' in attachment:
                # Content attachment
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(attachment['content'])
                
                encoders.encode_base64(part)
                part.add_header(
                    'Content-Disposition',
                    f'attachment; filename= {attachment.get("filename", "attachment")}'
                )
                msg.attach(part)
        
        except Exception as e:
            logger.error(f"Failed to add attachment: {str(e)}")
    
    def test_connection(self) -> bool:
        """Test SMTP connection"""
        try:
            with self._create_smtp_connection() as server:
                server.noop()  # Send a no-operation command
            logger.info("SMTP connection test successful")
            return True
        except Exception as e:
            logger.error(f"SMTP connection test failed: {str(e)}")
            return False
    
    def send_test_email(self, to_email: str) -> bool:
        """Send a test email to verify configuration"""
        subject = "Test Email from MailCourier Python"
        body = """
        <html>
        <body>
            <h2>Test Email</h2>
            <p>This is a test email to verify your email configuration.</p>
            <p>If you received this email, your SMTP settings are working correctly.</p>
            <hr>
            <p><small>Sent from MailCourier Python</small></p>
        </body>
        </html>
        """
        
        return self.send_email(
            to_email=to_email,
            subject=subject,
            body=body,
            is_html=True
        )