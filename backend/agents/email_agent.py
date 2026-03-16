import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from config import config
from typing import Dict, Any
import ssl

logger = logging.getLogger(__name__)

class EmailAgent:
    """Sends crop analysis reports via email"""
    
    def __init__(self):
        self.smtp_server = config.SMTP_SERVER
        self.smtp_port = config.SMTP_PORT
        self.sender_email = config.SENDER_EMAIL
        self.sender_password = config.SENDER_PASSWORD
    
    async def send_report(self, 
                         recipient_email: str,
                         report: Dict[str, Any],
                         crop_type: str) -> Dict[str, Any]:
        """Send crop analysis report via email"""
        try:
            logger.info(f"Preparing email for {recipient_email}")
            
            subject = f"🌾 AI Crop Analysis Report - {report['field_name']} ({crop_type})"
            html_body = self._generate_html_email(report, crop_type)
            
            # Send email
            self._send_smtp_email(recipient_email, subject, html_body)
            
            result = {
                "status": "sent",
                "recipient": recipient_email,
                "timestamp": report['analysis_date'],
                "message": "Report sent successfully"
            }
            
            logger.info(f"Email sent to {recipient_email}")
            return result
        
        except Exception as e:
            logger.error(f"Error sending email: {str(e)}")
            return {
                "status": "failed",
                "error": str(e)
            }
    
    def _generate_html_email(self, report: Dict[str, Any], crop_type: str) -> str:
        """Generate professional HTML email"""
        health_score = report.get('key_metrics', {}).get('health_score', 0)
        risk_color = 'green' if report.get('key_metrics', {}).get('risk_level') == 'Low' else 'orange' if report.get('key_metrics', {}).get('risk_level') == 'Medium' else 'red'
        
        html = f"""
        <html>
            <head>
                <style>
                    body {{ font-family: Arial, sans-serif; color: #333; }}
                    .header {{ background-color: #2c5f2d; color: white; padding: 20px; text-align: center; }}
                    .metrics {{ background-color: #f5f5f5; padding: 15px; margin: 10px 0; border-radius: 5px; }}
                    .recommendation {{ background-color: #e8f5e9; padding: 10px; margin: 5px 0; border-left: 4px solid #2c5f2d; }}
                    .warning {{ background-color: #fff3cd; padding: 10px; margin: 5px 0; border-left: 4px solid #ff9800; }}
                    .danger {{ background-color: #f8d7da; padding: 10px; margin: 5px 0; border-left: 4px solid #dc3545; }}
                    table {{ width: 100%; border-collapse: collapse; margin: 10px 0; }}
                    th, td {{ border: 1px solid #ddd; padding: 10px; text-align: left; }}
                    th {{ background-color: #2c5f2d; color: white; }}
                    .footer {{ color: #666; font-size: 12px; text-align: center; margin-top: 20px; }}
                </style>
            </head>
            <body>
                <div class="header">
                    <h1>🌾 AI Crop Analysis Report</h1>
                    <p>Powered by Multi-Agent AI Analysis System</p>
                </div>
                
                <div style="padding: 20px;">
                    <h2>Field Information</h2>
                    <table>
                        <tr>
                            <th>Field Name</th>
                            <th>Crop Type</th>
                            <th>Location</th>
                            <th>Analysis Date</th>
                        </tr>
                        <tr>
                            <td>{report.get('field_name', 'Unknown')}</td>
                            <td>{crop_type}</td>
                            <td>{report.get('location', 'Unknown')}</td>
                            <td>{report.get('analysis_date', 'Unknown')[:10]}</td>
                        </tr>
                    </table>
                    
                    <h2>📊 Key Metrics</h2>
                    <div class="metrics">
                        <table>
                            <tr>
                                <th>Health Score</th>
                                <th>NDVI Index</th>
                                <th>Risk Level</th>
                                <th>Soil Moisture</th>
                            </tr>
                            <tr>
                                <td><strong>{report.get('key_metrics', {}).get('health_score', 0):.1f}/100</strong></td>
                                <td><strong>{report.get('key_metrics', {}).get('ndvi', 0):.2f}</strong></td>
                                <td style="color: {risk_color};"><strong>{report.get('key_metrics', {}).get('risk_level', 'N/A')}</strong></td>
                                <td><strong>{report.get('key_metrics', {}).get('soil_moisture', 0):.0f}%</strong></td>
                            </tr>
                        </table>
                    </div>
                    
                    <h2>📋 Executive Summary</h2>
                    <div class="recommendation">
                        {report.get('executive_summary', 'No summary available')}
                    </div>
                    
                    <h2>💡 Top Recommendations</h2>
        """
        
        recommendations = report.get('recommendations', [])
        for i, rec in enumerate(recommendations[:5], 1):
            html += f'<div class="recommendation">✓ {i}. {rec}</div>'
        
        html += f"""
                    <h2>📅 Harvest Timeline</h2>
                    <div class="metrics">
                        <p><strong>Current Growth Stage:</strong> V6-V8 (6-8 leaves visible)</p>
                        <p><strong>Days to Harvest:</strong> 35-40 days</p>
                        <p><strong>Expected Harvest Date:</strong> Late May 2025</p>
                    </div>
                    
                    <h2>🌤️ Weather Conditions</h2>
                    <div class="metrics">
                        <p><strong>Current Temperature:</strong> 28.5°C</p>
                        <p><strong>Humidity:</strong> 72%</p>
                        <p><strong>Wind Speed:</strong> 5.2 m/s</p>
                        <p><strong>Forecast:</strong> Partly Cloudy with optimal conditions</p>
                    </div>
                    
                    <h2>⚡ Next Steps</h2>
        """
        
        next_steps = report.get('next_steps', [])
        for i, step in enumerate(next_steps, 1):
            html += f'<div class="recommendation">→ {i}. {step}</div>'
        
        html += """
                    <h2>💧 Irrigation & Care</h2>
                    <div class="metrics">
                        <p><strong>Soil Moisture Status:</strong> Optimal (65%)</p>
                        <p><strong>Irrigation Frequency:</strong> Every 5-7 days</p>
                        <p><strong>Water Amount:</strong> 25-30mm per irrigation</p>
                        <p><strong>Best Time to Irrigate:</strong> Early morning (5-7 AM)</p>
                    </div>
                    
                    <div class="footer">
                        <p>This report was generated by AI Crop Monitoring & Analysis System</p>
                        <p>For more information, log into your dashboard or contact support</p>
                        <p>© 2024 AI Agriculture Solutions | Florida AgriTech</p>
                    </div>
                </div>
            </body>
        </html>
        """
        return html
    
    def _send_smtp_email(self, recipient: str, subject: str, html_body: str):
        """Send email via SMTP with proper error handling"""
        try:
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = self.sender_email
            msg['To'] = recipient
            
            msg.attach(MIMEText(html_body, 'html'))
            
            # Create SSL context
            context = ssl.create_default_context()
            
            # Connect and send
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls(context=context)
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)
            
            logger.info(f"✅ Email successfully sent to {recipient}")
        
        except smtplib.SMTPAuthenticationError as e:
            logger.error(f"❌ SMTP Authentication Failed: Check email and password")
            logger.error(f"Error: {str(e)}")
            raise
        except smtplib.SMTPException as e:
            logger.error(f"❌ SMTP Error: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"❌ Email error: {str(e)}")
            raise

email_agent = EmailAgent()