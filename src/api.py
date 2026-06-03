from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from src.database import SessionLocal, SafetyViolationLog

# Initialize the web application
app = FastAPI(title="Industrial Safety Sentinel Dashboard")

@app.get("/", response_class=HTMLResponse)
def get_dashboard():
    """
    Serves a beautiful, real-time visual dashboard for plant managers.
    """
    db = SessionLocal()
    try:
        # Fetch the last 50 violations to display in the table
        logs = db.query(SafetyViolationLog).order_by(SafetyViolationLog.id.desc()).limit(50).all()
        total_violations = db.query(SafetyViolationLog).count()
    finally:
        db.close()

    # Build a clean, modern HTML structure with embedded styling
    table_rows = ""
    for log in logs:
        # Format the timestamp nicely
        formatted_time = log.timestamp.strftime("%Y-%m-%d %H:%M:%S") if log.timestamp else "N/A"
        table_rows += f"""
        <tr style="border-bottom: 1px solid #e2e8f0;">
            <td style="padding: 12px; font-weight: 500; color: #1e293b;">#{log.id}</td>
            <td style="padding: 12px; color: #475569;">{log.employee_name}</td>
            <td style="padding: 12px;"><span style="background: #fee2e2; color: #991b1b; padding: 4px 8px; border-radius: 4px; font-size: 0.85rem; font-weight: 600;">{log.violation_type}</span></td>
            <td style="padding: 12px; color: #64748b;">{formatted_time}</td>
        </tr>
        """

    # The actual web page interface
    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Safety Sentinel Live Dashboard</title>
    </head>
    <body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; background-color: #f8fafc; margin: 0; padding: 40px; color: #0f172a;">
        <div style="max-width: 1000px; margin: 0 auto;">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 32px;">
                <div>
                    <h1 style="margin: 0; font-size: 2rem; font-weight: 700; letter-spacing: -0.05em;">Safety Sentinel</h1>
                    <p style="margin: 4px 0 0 0; color: #64748b;">Live Plant Compliance & AI Surveillance Monitoring</p>
                </div>
                <div style="background: #bbf7d0; color: #166534; padding: 8px 16px; border-radius: 20px; font-weight: 600; font-size: 0.9rem; display: flex; align-items: center; gap: 6px;">
                    <span style="width: 8px; height: 8px; background: #15803d; border-radius: 50%; display: inline-block;"></span> AI Engine Online
                </div>
            </div>

            <div style="background: white; border-radius: 12px; padding: 24px; box-shadow: 0 1px 3px rgba(0,0,0,0.05); border: 1px solid #e2e8f0; margin-bottom: 32px;">
                <p style="margin: 0; text-transform: uppercase; font-size: 0.75rem; letter-spacing: 0.05em; color: #64748b; font-weight: 600;">Total Detected Infractions</p>
                <h2 style="margin: 8px 0 0 0; font-size: 2.5rem; font-weight: 800; color: #0f172a;">{total_violations}</h2>
            </div>

            <div style="background: white; border-radius: 12px; box-shadow: 0 1px 3px rgba(0,0,0,0.05); border: 1px solid #e2e8f0; overflow: hidden;">
                <div style="padding: 20px; border-bottom: 1px solid #e2e8f0;">
                    <h3 style="margin: 0; font-size: 1.1rem; font-weight: 600;">Recent Compliance Incidents</h3>
                </div>
                <div style="overflow-x: auto;">
                    <table style="width: 100%; border-collapse: collapse; text-align: left; font-size: 0.95rem;">
                        <thead>
                            <tr style="background: #f1f5f9; border-bottom: 1px solid #e2e8f0; color: #475569; font-weight: 600;">
                                <th style="padding: 12px;">ID</th>
                                <th style="padding: 12px;">Worker</th>
                                <th style="padding: 12px;">Infraction Details</th>
                                <th style="padding: 12px;">Timestamp</th>
                            </tr>
                        </thead>
                        <tbody>
                            {table_rows if table_rows else '<tr><td colspan="4" style="padding: 24px; text-align: center; color: #94a3b8;">No violations logged yet. Perfect safety record!</td></tr>'}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

@app.get("/api/violations")
def get_recent_violations(limit: int = 50):
    """
    Fetches the raw JSON data for the most recent safety violations.
    """
    db = SessionLocal()
    try:
        recent_logs = db.query(SafetyViolationLog).order_by(SafetyViolationLog.id.desc()).limit(limit).all()
        return recent_logs
    finally:
        db.close()