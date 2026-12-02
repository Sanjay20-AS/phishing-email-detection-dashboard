const SYNTHETIC_EXAMPLES = [
  {
    title: "Credential Phishing (Synthetic Example)",
    risk: "HIGH",
    sender: "IT Support <helpdesk@corp-mail.test> via security@auth-portal.test",
    excerpt:
      "Urgent: Verify your CorpMail password within 4 hours at http://192.0.2.10:8080/sso/login to avoid lockout.",
    indicators: [
      "Display name spoofs a different domain (corp-mail.test vs auth-portal.test).",
      "Raw IP-address URL with non-standard port.",
      "Urgency + credential verification demand.",
    ],
    action: "Do not click the link. Verify account status directly via your official internal IT portal and report the email.",
  },
  {
    title: "Payment / Invoice Fraud (Synthetic Example)",
    risk: "HIGH",
    sender: "billing@ap-invoices.test (Reply-To: remit@external-drop.test)",
    excerpt:
      "Overdue Invoice REF-901: Our bank account changed. Settle immediately at https://vendor-remit.test/pay/REF-901.",
    indicators: [
      "Reply-To domain differs from From domain.",
      "Unexpected wire/ACH remittance change with past-due pressure.",
    ],
    action: "Confirm any payment or bank-detail change out-of-band using a known trusted phone number.",
  },
  {
    title: "Delivery / Parcel Deception (Synthetic Example)",
    risk: "MEDIUM",
    sender: "dispatch@parcel-track.test",
    excerpt:
      "Parcel REF-442 held at distribution hub. Confirm your shipping address and customs fee at https://express-route.test/track/REF-442.",
    indicators: [
      "Unexpected parcel/customs fee demand.",
      "Sender domain differs from action link domain.",
    ],
    action: "Check tracking directly on the carrier's official website rather than following email links.",
  },
];

export function AwarenessPage() {
  return (
    <div className="mx-auto max-w-5xl space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-50">Phishing Awareness Center</h1>
        <p className="mt-1 text-xs text-slate-400">
          Educational guidance and clearly labeled synthetic (.test) examples for SOC analysts and
          staff.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
        <section className="rounded-xl border border-slate-800 bg-slate-900/70 p-5">
          <h2 className="text-sm font-semibold text-cyan-300">1. Sender &amp; Header Checks</h2>
          <p className="mt-2 text-xs leading-relaxed text-slate-300">
            Compare the display name against the actual email address and check for Reply-To
            mismatches. Attackers often spoof executive or IT names using external domains.
          </p>
        </section>
        <section className="rounded-xl border border-slate-800 bg-slate-900/70 p-5">
          <h2 className="text-sm font-semibold text-cyan-300">2. Suspicious URLs</h2>
          <p className="mt-2 text-xs leading-relaxed text-slate-300">
            Watch for raw IP addresses, punycode (`xn--`), excessive subdomains, or links pointing
            to unrelated domains. Never click links to verify security alerts.
          </p>
        </section>
        <section className="rounded-xl border border-slate-800 bg-slate-900/70 p-5">
          <h2 className="text-sm font-semibold text-cyan-300">3. Safe Handling &amp; Reporting</h2>
          <p className="mt-2 text-xs leading-relaxed text-slate-300">
            Do not open unexpected attachments or reply to suspicious senders. Export as `.eml`
            and submit to the Email Analysis tool or report to your security team.
          </p>
        </section>
      </div>

      <section className="space-y-4">
        <h2 className="text-sm font-semibold uppercase tracking-wider text-slate-300">
          Synthetic Phishing Examples (Non-Functional .test Domains)
        </h2>
        {SYNTHETIC_EXAMPLES.map((ex) => (
          <article
            key={ex.title}
            className="rounded-xl border border-slate-800 bg-slate-900/70 p-5 space-y-3"
          >
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h3 className="text-base font-semibold text-slate-100">{ex.title}</h3>
              <span className="rounded-full border border-orange-500/40 bg-orange-500/15 px-2.5 py-0.5 text-xs font-semibold text-orange-300">
                {ex.risk} RISK
              </span>
            </div>
            <p className="font-mono text-xs text-slate-400">From: {ex.sender}</p>
            <p className="rounded-lg border border-slate-800 bg-slate-950/60 p-3 text-xs text-slate-200">
              {ex.excerpt}
            </p>
            <div>
              <p className="text-xs font-semibold text-slate-300">Indicators to Notice:</p>
              <ul className="mt-1 list-disc space-y-1 pl-5 text-xs text-slate-300">
                {ex.indicators.map((ind) => (
                  <li key={ind}>{ind}</li>
                ))}
              </ul>
            </div>
            <p className="text-xs text-emerald-300">
              <strong>Recommended Action:</strong> {ex.action}
            </p>
          </article>
        ))}
      </section>
    </div>
  );
}
