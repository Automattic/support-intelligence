import schedule
import time
from dotenv import load_dotenv

load_dotenv()

from zendesk import ZendeskClient
from analyzer import analyze_ticket
import memory
import reporter

zendesk = ZendeskClient()


def process_tickets(tickets: list) -> int:
    for ticket in tickets:
        ticket_id = str(ticket["id"])
        try:
            analysis = analyze_ticket(ticket)
            memory.update_ticket(ticket_id, analysis)
        except Exception as e:
            print(f"  Could not analyze ticket #{ticket_id}: {e}")
    return len(tickets)


def full_scan():
    print("\nRunning full scan...")
    tickets = zendesk.get_all_tickets()
    total = process_tickets(tickets)
    memory.set_last_run_time("full")
    memory.set_last_run_time("incremental")

    report = reporter.format_report(
        frustrated=memory.get_frustrated_tickets(),
        trends=memory.get_trends(),
        total_scanned=total,
        scan_type="Start of Shift Briefing",
    )
    reporter.print_report(report)
    reporter.send_slack(report)


def incremental_scan():
    last_run = memory.get_last_run_time("incremental")
    if not last_run:
        full_scan()
        return

    print(f"\nRunning incremental scan (since {last_run.strftime('%H:%M')})...")
    tickets = zendesk.get_updated_tickets(since=last_run)
    total = process_tickets(tickets)
    memory.set_last_run_time("incremental")

    report = reporter.format_report(
        frustrated=memory.get_frustrated_tickets(),
        trends=memory.get_trends(),
        total_scanned=total,
        scan_type="Hourly Update",
    )
    reporter.print_report(report)
    reporter.send_slack(report)


def start_shift():
    print("Support Intelligence started. Press Ctrl+C to stop.")
    full_scan()
    schedule.every().hour.do(incremental_scan)
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)
    except KeyboardInterrupt:
        print("\nShift ended. Goodbye!")


if __name__ == "__main__":
    start_shift()
