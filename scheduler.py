import time
from datetime import datetime, timedelta
import os
import subprocess
import sys

def run_weekly_job(job_function, run_day=0, run_time="09:00"):
    """
    Runs a job function on a weekly schedule using standard python library.
    run_day: 0 (Monday) to 6 (Sunday)
    run_time: "HH:MM" format (24-hour clock)
    """
    print(f"Initializing weekly scheduler. Scheduled to run every week on day {run_day} at {run_time}.")
    
    try:
        target_hour, target_min = map(int, run_time.split(":"))
    except ValueError:
        print("Error: run_time must be in HH:MM format.")
        sys.exit(1)
        
    while True:
        now = datetime.now()
        
        # Calculate next run time
        days_ahead = run_day - now.weekday()
        if days_ahead <= 0: # Target is today or earlier in the week
            if days_ahead == 0:
                # Check if target time has already passed today
                target_today = now.replace(hour=target_hour, minute=target_min, second=0, microsecond=0)
                if now >= target_today:
                    days_ahead = 7
            else:
                days_ahead += 7
                
        next_run = now + timedelta(days=days_ahead)
        next_run = next_run.replace(hour=target_hour, minute=target_min, second=0, microsecond=0)
        
        sleep_seconds = (next_run - now).total_seconds()
        
        print(f"Next run scheduled for: {next_run.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Sleeping for {sleep_seconds:.1f} seconds (approx. {sleep_seconds/3600:.2f} hours)...")
        
        try:
            time.sleep(sleep_seconds)
            print(f"Triggering scheduled run at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            job_function()
        except KeyboardInterrupt:
            print("\nScheduler stopped by user.")
            break
        except Exception as e:
            print(f"Error during scheduled job execution: {e}")
            print("Retrying in 60 seconds...")
            time.sleep(60)

def trigger_agent_run():
    """
    Triggers run_agent.py as a subprocess to keep environments isolated and log outputs.
    """
    script_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "run_agent.py")
    print(f"Running automated weekly project health update: {script_path}")
    result = subprocess.run([sys.executable, script_path], capture_output=True, text=True)
    if result.returncode == 0:
        print("Weekly update run succeeded!")
        print(result.stdout)
    else:
        print("Weekly update run failed!")
        print(result.stderr)

if __name__ == "__main__":
    # If run directly, schedules the weekly run on Monday at 09:00 AM by default
    run_weekly_job(trigger_agent_run, run_day=0, run_time="09:00")
