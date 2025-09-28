import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List, Dict
from config import Config
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EmailService:
    def __init__(self):
        self.smtp_server = Config.SMTP_SERVER
        self.smtp_port = Config.SMTP_PORT
        self.username = Config.SMTP_USERNAME
        self.password = Config.SMTP_PASSWORD
        self.admin_email = Config.ADMIN_EMAIL
    
    def send_quiz_invitation(self, candidate_email: str, candidate_name: str, quiz_link: str) -> bool:
        """
        Send quiz invitation email to candidate
        """
        try:
            subject = "Internship Selection - Quiz Invitation"
            
            html_body = f"""
            <html>
            <body>
                <h2>Dear {candidate_name},</h2>
                <p>Congratulations! You have been selected to participate in our internship selection process.</p>
                <p>Please complete the quiz by clicking the link below:</p>
                <p><a href="{Config.HOST}:{Config.PORT}{quiz_link}" style="background-color: #4CAF50; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">Take Quiz</a></p>
                <p>Please note:</p>
                <ul>
                    <li>The quiz is timed</li>
                    <li>Each question carries 1 mark</li>
                    <li>Make sure you have a stable internet connection</li>
                    <li>Complete the quiz in one session</li>
                </ul>
                <p>Good luck!</p>
                <p>Best regards,<br>Internship Selection Team</p>
            </body>
            </html>
            """
            
            return self._send_email(candidate_email, subject, html_body)
            
        except Exception as e:
            logger.error(f"Error sending quiz invitation to {candidate_email}: {str(e)}")
            return False
    
    def send_shortlist_notification(self, candidate_email: str, candidate_name: str, video_deadline: str) -> bool:
        """
        Send shortlist notification with video submission details
        """
        try:
            subject = "Congratulations! You've been shortlisted for video submission"
            
            html_body = f"""
            <html>
            <body>
                <h2>Dear {candidate_name},</h2>
                <p>Congratulations! You have been shortlisted for the next round of our internship selection process.</p>
                <p>You are now required to submit a video response. Please follow the instructions below:</p>
                <ul>
                    <li>Record a video answering the given prompt</li>
                    <li>Keep the video concise and professional</li>
                    <li>Submit your video before: <strong>{video_deadline}</strong></li>
                </ul>
                <p><a href="{Config.HOST}:{Config.PORT}/quiz/video-submission" style="background-color: #2196F3; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">Submit Video</a></p>
                <p>Best of luck!</p>
                <p>Best regards,<br>Internship Selection Team</p>
            </body>
            </html>
            """
            
            return self._send_email(candidate_email, subject, html_body)
            
        except Exception as e:
            logger.error(f"Error sending shortlist notification to {candidate_email}: {str(e)}")
            return False
    
    def send_video_submission_invitation(self, candidate_email: str, candidate_name: str, video_link: str) -> bool:
        """
        Send video submission invitation to shortlisted candidates
        """
        try:
            subject = "Congratulations! Video Submission Invitation"
            
            html_body = f"""
            <html>
            <body>
                <h2>Dear {candidate_name},</h2>
                <p>Congratulations! You have been shortlisted for the next round of our internship selection process.</p>
                <p>You are now invited to submit a video response. Please click the link below to access the video submission portal:</p>
                <p><a href="{video_link}" style="background-color: #4CAF50; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">Submit Video</a></p>
                <p>Video Submission Guidelines:</p>
                <ul>
                    <li>Record a 2-3 minute video introducing yourself</li>
                    <li>Explain why you're interested in this internship</li>
                    <li>Highlight your relevant skills and experience</li>
                    <li>Upload your video as a public drive link (Google Drive, Dropbox, etc.)</li>
                </ul>
                <p>Deadline: 7 days from now</p>
                <p>Good luck!</p>
                <p>Best regards,<br>Internship Selection Team</p>
            </body>
            </html>
            """
            
            return self._send_email(candidate_email, subject, html_body)
            
        except Exception as e:
            logger.error(f"Error sending video invitation to {candidate_email}: {str(e)}")
            return False

    def send_rejection_email(self, candidate_email: str, candidate_name: str) -> bool:
        """
        Send rejection email to non-shortlisted candidates
        """
        try:
            subject = "Internship Selection Update"
            
            html_body = f"""
            <html>
            <body>
                <h2>Dear {candidate_name},</h2>
                <p>Thank you for participating in our internship selection process.</p>
                <p>After careful consideration, we regret to inform you that we will not be moving forward with your application at this time.</p>
                <p>We appreciate your interest in our program and wish you the best in your future endeavors.</p>
                <p>Best regards,<br>Internship Selection Team</p>
            </body>
            </html>
            """
            
            return self._send_email(candidate_email, subject, html_body)
            
        except Exception as e:
            logger.error(f"Error sending rejection email to {candidate_email}: {str(e)}")
            return False

    def send_rejection_notification(self, candidate_email: str, candidate_name: str) -> bool:
        """
        Send rejection notification
        """
        try:
            subject = "Internship Selection Update"
            
            html_body = f"""
            <html>
            <body>
                <h2>Dear {candidate_name},</h2>
                <p>Thank you for participating in our internship selection process.</p>
                <p>After careful consideration, we regret to inform you that we will not be moving forward with your application at this time.</p>
                <p>We appreciate your interest in our program and wish you the best in your future endeavors.</p>
                <p>Best regards,<br>Internship Selection Team</p>
            </body>
            </html>
            """
            
            return self._send_email(candidate_email, subject, html_body)
            
        except Exception as e:
            logger.error(f"Error sending rejection notification to {candidate_email}: {str(e)}")
            return False
    
    def send_bulk_emails(self, email_list: List[Dict], email_type: str) -> Dict:
        """
        Send bulk emails to multiple candidates
        """
        results = {
            "successful": 0,
            "failed": 0,
            "errors": []
        }
        
        for email_data in email_list:
            try:
                if email_type == "shortlist":
                    success = self.send_shortlist_notification(
                        email_data["email"],
                        email_data["name"],
                        email_data["deadline"]
                    )
                elif email_type == "rejection":
                    success = self.send_rejection_notification(
                        email_data["email"],
                        email_data["name"]
                    )
                else:
                    success = False
                
                if success:
                    results["successful"] += 1
                else:
                    results["failed"] += 1
                    results["errors"].append(f"Failed to send {email_type} email to {email_data['email']}")
                    
            except Exception as e:
                results["failed"] += 1
                results["errors"].append(f"Error sending email to {email_data['email']}: {str(e)}")
        
        return results
    
    def _send_email(self, recipient_email: str, subject: str, html_body: str) -> bool:
        """
        Send email using SMTP
        """
        try:
            # Create message
            message = MIMEMultipart("alternative")
            message["Subject"] = subject
            message["From"] = self.username
            message["To"] = recipient_email
            
            # Create HTML part
            html_part = MIMEText(html_body, "html")
            message.attach(html_part)
            
            # Create secure connection and send email
            context = ssl.create_default_context()
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls(context=context)
                server.login(self.username, self.password)
                server.sendmail(self.username, recipient_email, message.as_string())
            
            logger.info(f"Email sent successfully to {recipient_email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email to {recipient_email}: {str(e)}")
            return False
