"""Deterministic scenario-driven synthetic phishing and benign email generator.

Generates 4,000 fictional email samples across 8 categories for Phase 3.
All sender domains and URLs use reserved `.test` domains.
"""

from __future__ import annotations

import argparse
import csv
import json
import random
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

GENERATOR_VERSION = "1.0.0"
DEFAULT_SEED = 20261202
DEFAULT_OUTPUT_PATH = Path("data/synthetic/generated_emails.csv")

REQUIRED_FIELDS = (
    "email_id",
    "sender",
    "subject",
    "body",
    "email_category",
    "label",
    "source",
    "difficulty",
    "scenario_id",
)

DIFFICULTIES = ("easy", "medium", "hard")


@dataclass(frozen=True)
class CategorySpec:
    name: str
    label: int
    target_count: int
    domains: tuple[str, ...]
    local_parts: tuple[str, ...]
    scenarios: tuple[str, ...]
    subjects: tuple[str, ...]
    openings: tuple[str, ...]
    actions: tuple[str, ...]
    closings: tuple[str, ...]


CATEGORY_SPECS: tuple[CategorySpec, ...] = (
    CategorySpec(
        name="credential_phishing",
        label=1,
        target_count=600,
        domains=("auth-portal.test", "sso-verify.test", "mail-access.test", "identity-desk.test"),
        local_parts=("security", "sso-admin", "noreply", "helpdesk", "auth-team"),
        scenarios=(
            "cred_mfa_reset",
            "cred_password_expiry",
            "cred_sso_session",
            "cred_webmail_quota",
            "cred_vpn_reauth",
            "cred_cloud_token",
            "cred_device_trust",
        ),
        subjects=(
            "Action Required: Verify your {service} credentials",
            "Your {service} password expires in {hours} hours",
            "Unusual sign-in detected on your {service} account",
            "Re-authenticate your {service} session ({ref})",
            "Mailbox quota exceeded — confirm {service} access",
            "MFA enrollment update required for {service}",
        ),
        openings=(
            "Our automated access monitor flagged a pending verification on your {service} profile.",
            "Your corporate {service} credentials are scheduled for rotation today.",
            "We detected a new browser sign-in attempt to {service} from an unrecognized location.",
            "Your {service} mailbox storage has reached 98% capacity and requires confirmation.",
        ),
        actions=(
            "Confirm your sign-in details at https://{domain}/verify/{ref} before {hours}h.",
            "Complete the identity check via https://{domain}/sso/login?ticket={ref}.",
            "Review and validate your session at https://{domain}/auth/{ref} to avoid lockout.",
        ),
        closings=("IT Identity Operations", "Messaging Support", "Enterprise Access Team"),
    ),
    CategorySpec(
        name="account_impersonation",
        label=1,
        target_count=500,
        domains=("exec-office.test", "hr-partner.test", "vendor-portal.test", "corp-dir.test"),
        local_parts=("director.office", "hr.updates", "cfo.desk", "it.support", "payroll.team"),
        scenarios=(
            "imp_ceo_request",
            "imp_hr_policy",
            "imp_it_admin",
            "imp_payroll_update",
            "imp_board_brief",
            "imp_vendor_rep",
            "imp_legal_counsel",
        ),
        subjects=(
            "Quick favor needed before {hours}pm ({ref})",
            "Updated direct deposit form — {service} ({ref})",
            "Confidential: {service} review needed today",
            "From Leadership: Please handle {ref} discreetly",
            "HR Policy Acknowledgment required ({ref})",
        ),
        openings=(
            "I am stepping into a client meeting and need you to handle a time-sensitive {service} item.",
            "Per leadership review, all staff must confirm their {service} profile details today.",
            "I am reaching out from my alternate address regarding reference {ref}.",
            "Please review the updated {service} onboarding record assigned to your department.",
        ),
        actions=(
            "Reply directly or submit confirmation at https://{domain}/portal/{ref}.",
            "Open the shared summary at https://{domain}/docs/{ref} and confirm receipt.",
            "Validate your employee record at https://{domain}/hr/{ref} within {hours} hours.",
        ),
        closings=("Executive Office", "People Operations", "Corporate Administration"),
    ),
    CategorySpec(
        name="payment_invoice_fraud",
        label=1,
        target_count=500,
        domains=("billing-remit.test", "ap-invoices.test", "vendor-pay.test", "finance-wire.test"),
        local_parts=("billing", "accounts", "remittance", "invoices", "ar-desk"),
        scenarios=(
            "pay_overdue_invoice",
            "pay_bank_change",
            "pay_wire_urgent",
            "pay_subscription_fail",
            "pay_po_discrepancy",
            "pay_tax_refund",
            "pay_cloud_overage",
        ),
        subjects=(
            "Overdue Invoice {ref} — Remittance Update",
            "Updated ACH/Wire instructions for {service} ({ref})",
            "Payment failed for {service} subscription ({ref})",
            "Final Notice: Past-due balance on {ref}",
            "Purchase Order {ref} — Remittance verification",
        ),
        openings=(
            "Our finance team updated our settlement bank account for invoice {ref}.",
            "Your {service} billing cycle failed to process due to an expired payment method.",
            "Invoice {ref} remains unpaid past the net-30 terms and requires immediate settlement.",
            "Please apply the attached remittance instructions for {service} order {ref}.",
        ),
        actions=(
            "View and settle the statement at https://{domain}/pay/{ref}.",
            "Download the updated remittance form at https://{domain}/invoice/{ref}.",
            "Update your billing method at https://{domain}/billing/{ref} within {hours} hours.",
        ),
        closings=("Accounts Receivable", "Vendor Billing Desk", "Finance Operations"),
    ),
    CategorySpec(
        name="delivery_parcel_phishing",
        label=1,
        target_count=400,
        domains=("parcel-track.test", "express-route.test", "courier-desk.test", "ship-alert.test"),
        local_parts=("tracking", "dispatch", "delivery-alert", "courier", "notices"),
        scenarios=(
            "del_address_incomplete",
            "del_customs_fee",
            "del_missed_attempt",
            "del_signature_req",
            "del_warehouse_hold",
            "del_express_redirect",
        ),
        subjects=(
            "Delivery Attempt Failed — Tracking {ref}",
            "Customs clearance fee required for parcel {ref}",
            "Confirm your shipping address for {ref}",
            "Parcel {ref} held at local distribution hub",
            "Reschedule your {service} delivery ({ref})",
        ),
        openings=(
            "Our courier could not complete delivery of parcel {ref} due to an incomplete street number.",
            "Shipment {ref} is currently held pending a small customs processing confirmation.",
            "A signature is required before {service} can release package {ref}.",
            "Your {service} express parcel {ref} will be returned to sender if unconfirmed.",
        ),
        actions=(
            "Confirm your delivery slot at https://{domain}/track/{ref}.",
            "Update your address details at https://{domain}/redelivery/{ref}.",
            "Complete clearance confirmation at https://{domain}/customs/{ref}.",
        ),
        closings=("Parcel Dispatch Center", "Express Logistics", "Delivery Support"),
    ),
    CategorySpec(
        name="urgency_threat_phishing",
        label=1,
        target_count=400,
        domains=("compliance-alert.test", "legal-notice.test", "account-hold.test", "sec-warn.test"),
        local_parts=("compliance", "legal-desk", "abuse-team", "enforcement", "alerts"),
        scenarios=(
            "urg_account_suspension",
            "urg_legal_subpoena",
            "urg_policy_violation",
            "urg_license_revoke",
            "urg_audit_penalty",
            "urg_data_deletion",
        ),
        subjects=(
            "URGENT: Account suspension scheduled in {hours} hours ({ref})",
            "Compliance Violation Notice — Case {ref}",
            "Final Warning: {service} data deletion pending ({ref})",
            "Immediate action required: {service} audit {ref}",
            "Legal Notice: Response required for {ref}",
        ),
        openings=(
            "Your {service} account has been flagged for a policy violation under case {ref}.",
            "Failure to respond within {hours} hours will result in permanent suspension of {service}.",
            "An automated compliance audit identified an unresolved issue on reference {ref}.",
            "All archived {service} records will be purged unless you verify ownership.",
        ),
        actions=(
            "Submit your appeal immediately at https://{domain}/appeal/{ref}.",
            "Review the compliance notice at https://{domain}/case/{ref}.",
            "Verify account ownership at https://{domain}/restore/{ref} before the deadline.",
        ),
        closings=("Trust & Safety", "Compliance Enforcement", "Account Review Board"),
    ),
    CategorySpec(
        name="benign_business",
        label=0,
        target_count=800,
        domains=("acme-corp.test", "northwind.test", "contoso-ops.test", "fabrikam.test"),
        local_parts=("alex.morgan", "priya.nair", "david.chen", "sarah.lee", "pmo-team"),
        scenarios=(
            "biz_sprint_planning",
            "biz_qbr_deck",
            "biz_budget_review",
            "biz_client_followup",
            "biz_onboarding_sched",
            "biz_architecture_sync",
            "biz_release_notes",
            "biz_vendor_renewal",
        ),
        subjects=(
            "Re: {service} sprint planning notes ({ref})",
            "Q4 {service} review agenda — {ref}",
            "Follow-up from today's {service} sync ({ref})",
            "Updated timeline for {service} milestone {ref}",
            "Meeting notes: {service} architecture ({ref})",
        ),
        openings=(
            "Thanks everyone for joining today's {service} review. I have summarized our action items below.",
            "Sharing the updated schedule for {service} deliverable {ref} ahead of Friday's check-in.",
            "Please let me know if the proposed {hours}:00 slot works for the {service} walkthrough.",
            "Attached in our internal workspace is the draft {service} roadmap for {ref}.",
        ),
        actions=(
            "You can review the notes in the shared workspace at https://{domain}/wiki/{ref}.",
            "Let me know your feedback before Thursday's standup.",
            "No immediate action is needed; this is for visibility ahead of next week.",
        ),
        closings=("Best regards,\nAlex", "Thanks,\nPriya", "Regards,\nDavid"),
    ),
    CategorySpec(
        name="benign_personal",
        label=0,
        target_count=400,
        domains=("personal-mail.test", "family-net.test", "friends-hub.test", "local-club.test"),
        local_parts=("sam.taylor", "jordan.kim", "maya.patel", "chris.wong", "elena.ross"),
        scenarios=(
            "per_weekend_dinner",
            "per_book_club",
            "per_trip_photos",
            "per_gym_schedule",
            "per_coffee_catchup",
            "per_birthday_plan",
        ),
        subjects=(
            "Weekend dinner plans ({ref})",
            "Photos from the {service} hike!",
            "Are you free for coffee around {hours}?",
            "Book club pick for next month ({ref})",
            "Quick question about Saturday's {service}",
        ),
        openings=(
            "Hope your week is going well! Are we still on for dinner this Saturday?",
            "I finally sorted through the photos from our {service} trip and wanted to share.",
            "Just checking in to see if {hours}:30 works for catching up this week.",
            "Here is the reading list we talked about for next month's {service} meetup.",
        ),
        actions=(
            "Text or reply whenever you get a chance.",
            "I uploaded the album to our shared folder at https://{domain}/photos/{ref}.",
            "Looking forward to catching up soon!",
        ),
        closings=("Talk soon,\nSam", "Best,\nJordan", "Cheers,\nMaya"),
    ),
    CategorySpec(
        name="benign_notification",
        label=0,
        target_count=400,
        domains=("ci-notify.test", "calendar-sys.test", "ticket-sys.test", "monitoring.test"),
        local_parts=("notifications", "ci-bot", "calendar", "tickets", "status"),
        scenarios=(
            "not_ci_build_pass",
            "not_calendar_reminder",
            "not_ticket_resolved",
            "not_weekly_digest",
            "not_backup_complete",
            "not_pr_merged",
        ),
        subjects=(
            "[CI] Build #{ref} succeeded for {service}",
            "Reminder: {service} sync in {hours} hours",
            "Ticket {ref} marked as Resolved",
            "Weekly {service} summary digest ({ref})",
            "Backup job {ref} completed cleanly",
        ),
        openings=(
            "Automated notification: {service} pipeline {ref} completed with 0 errors.",
            "This is a scheduled reminder for your upcoming {service} calendar event.",
            "Support ticket {ref} has been updated to Resolved by the engineering team.",
            "Your nightly {service} backup job {ref} finished within the expected window.",
        ),
        actions=(
            "View the full log in your dashboard at https://{domain}/runs/{ref}.",
            "This is an automated status message; no reply is required.",
            "Manage notification preferences at https://{domain}/settings/{ref}.",
        ),
        closings=("Automated Notification Service", "Engineering Tools", "System Status"),
    ),
)

SERVICES = (
    "Workspace",
    "CloudDrive",
    "CorpMail",
    "FinanceHub",
    "DevPortal",
    "HRConnect",
    "SecureVPN",
)

GREETINGS = ("Hello,", "Hi team,", "Dear user,", "Good afternoon,", "Hi,")


def _build_body(
    rng: random.Random,
    spec: CategorySpec,
    domain: str,
    service: str,
    ref: str,
    hours: int,
    difficulty: str,
) -> str:
    greeting = rng.choice(GREETINGS)
    opening = rng.choice(spec.openings).format(service=service, ref=ref, hours=hours)
    action = rng.choice(spec.actions).format(domain=domain, ref=ref, hours=hours)
    closing = rng.choice(spec.closings)

    if difficulty == "hard" and spec.label == 1:
        # Subtle pretexting without overt urgency markers
        return (
            f"{greeting}\n\n"
            f"{opening} Reference: {ref}.\n\n"
            f"{action}\n\n"
            f"{closing}"
        )
    if difficulty == "easy" and spec.label == 1:
        return (
            f"{greeting}\n\n"
            f"IMPORTANT NOTICE ({ref}): {opening}\n"
            f"Please complete this within {hours} hours.\n\n"
            f"{action}\n\n"
            f"{closing}"
        )
    return f"{greeting}\n\n{opening}\n\n{action}\n\n{closing}"


def generate_dataset(
    *,
    seed: int = DEFAULT_SEED,
    output_path: Path = DEFAULT_OUTPUT_PATH,
) -> dict[str, object]:
    """Generate the deterministic synthetic dataset CSV and return summary metadata."""
    rng = random.Random(seed)
    rows: list[dict[str, object]] = []
    seen_fingerprints: set[tuple[str, str, str]] = set()
    email_counter = 1

    for spec in CATEGORY_SPECS:
        for idx in range(spec.target_count):
            scenario_id = spec.scenarios[idx % len(spec.scenarios)]
            difficulty = DIFFICULTIES[idx % len(DIFFICULTIES)]

            # Retry with deterministic RNG advances if an exact (sender, subject, body) collides
            for attempt in range(25):
                domain = rng.choice(spec.domains)
                local = rng.choice(spec.local_parts)
                service = rng.choice(SERVICES)
                hours = rng.choice((2, 4, 6, 12, 24, 48))
                ref = f"REF-{seed % 1000}-{email_counter:04d}-{rng.randint(100, 999)}"
                if attempt > 0:
                    ref = f"{ref}-{attempt}"

                sender = f"{local}@{domain}"
                subject = rng.choice(spec.subjects).format(
                    service=service,
                    ref=ref,
                    hours=hours,
                )
                body = _build_body(rng, spec, domain, service, ref, hours, difficulty)
                fingerprint = (sender, subject, body)
                if fingerprint not in seen_fingerprints:
                    seen_fingerprints.add(fingerprint)
                    break
            else:
                raise RuntimeError(f"Failed to generate unique sample for {spec.name}")

            rows.append(
                {
                    "email_id": f"SYN-{email_counter:05d}",
                    "sender": sender,
                    "subject": subject,
                    "body": body,
                    "email_category": spec.name,
                    "label": spec.label,
                    "source": "synthetic",
                    "difficulty": difficulty,
                    "scenario_id": scenario_id,
                }
            )
            email_counter += 1

    rng.shuffle(rows)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=REQUIRED_FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    category_counts = dict(Counter(str(r["email_category"]) for r in rows))
    label_counts = dict(Counter(int(r["label"]) for r in rows))

    return {
        "generator_version": GENERATOR_VERSION,
        "seed": seed,
        "output_path": str(output_path),
        "total_samples": len(rows),
        "category_counts": category_counts,
        "label_counts": label_counts,
        "exact_duplicates": 0,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate synthetic phishing/benign email dataset.")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED, help="Random seed.")
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT_PATH,
        help="Output CSV path.",
    )
    args = parser.parse_args(argv)
    summary = generate_dataset(seed=args.seed, output_path=args.output)
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
