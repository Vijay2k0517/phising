from typing import List, Dict, Any


def _severity_from_score(score: int) -> Dict[str, str]:
    if score >= 90:
        return {'tag': '🚨 Critical', 'color': 'critical'}
    if score >= 75:
        return {'tag': '🔴 Dangerous', 'color': 'danger'}
    if score >= 50:
        return {'tag': '🟠 Harmful', 'color': 'harmful'}
    if score >= 35:
        return {'tag': '🟡 Suspicious', 'color': 'suspicious'}
    return {'tag': '🟢 Safe', 'color': 'safe'}


def _contains_signal(engine_results: List[Dict[str, Any]], keywords: List[str]) -> bool:
    for e in engine_results:
        name = (e.get('engine_name') or '').lower()
        findings = ' '.join([str(x).lower() for x in (e.get('findings') or [])])
        payload = f"{name} {findings}"
        for k in keywords:
            if k in payload:
                return True
    return False


def generate_recommendations(payload_type: str,
                             content: str,
                             mode: str,
                             user_type: str,
                             risk_score: int,
                             final_verdict: str,
                             engine_results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Produce a contextual recommendation block.

    Returns a dict with:
      - severity_tag, severity_color
      - immediate_action (one-line)
      - detailed_actions (list)
      - long_term (list)
      - flattened (list) suitable for `recommendations` field
    """
    severity = _severity_from_score(risk_score)

    signals = {
        'lookalike': _contains_signal(engine_results, ['lookalike', 'homoglyph', 'domain lookalike']),
        'redirect': _contains_signal(engine_results, ['redirect', 'redirection', 'unsafe redirection']),
        'attachment': _contains_signal(engine_results, ['attachment', '.pdf', '.html', '.docx', 'exe', 'zip']),
        'header_spoof': _contains_signal(engine_results, ['spf', 'dkim', 'dmarc', 'spoof', 'header']),
        'emotional': _contains_signal(engine_results, ['urgent', 'act now', 'immediately', 'asap', 'attention']),
        'otp': _contains_signal(engine_results, ['otp', 'one-time', 'verification code']),
        'ai_like': _contains_signal(engine_results, ['ai_generated', 'ai score', 'model confidence', 'ai-style']),
        'bank_words': _contains_signal(engine_results, ['bank', 'account', 'payment', 'invoice', 'transaction', 'billing']),
    }

    # Immediate action selection
    if severity['color'] == 'critical' or severity['color'] == 'danger':
        if payload_type in ('email', 'message') and signals['attachment']:
            immediate = 'Do NOT open attachments — they may contain malicious payloads.'
        elif signals['redirect']:
            immediate = 'Do NOT click the link — it redirects to an unsafe login page.'
        else:
            immediate = 'Do NOT reply or interact with this message; treat it as malicious.'
    elif severity['color'] == 'harmful':
        if signals['lookalike']:
            immediate = 'Avoid using the link — the domain looks like an impersonation.'
        elif signals['emotional']:
            immediate = 'Do NOT respond; the sender is pressuring you to act quickly.'
        else:
            immediate = 'Do not click links or share sensitive info until verified.'
    elif severity['color'] == 'suspicious':
        immediate = 'Do not follow instructions in the message until you verify the sender.'
    else:
        immediate = 'No immediate action needed; keep caution and verify if unsure.'

    # Detailed guidance tailored by input type and signals
    detailed: List[str] = []
    long_term: List[str] = []

    # Email-specific guidance
    if payload_type == 'email' or mode == 'email':
        if signals['header_spoof']:
            detailed.append('Check the sender domain by viewing the full email headers and verify SPF/DKIM/DMARC results.')
            detailed.append('If headers are spoofed, report the email to your IT/security team and delete it.')
        if signals['bank_words']:
            detailed.append('Do not use any links in the message; visit the bank’s official website directly and check your account.')
        if signals['attachment']:
            detailed.append('Scan attachments on an isolated VM or upload to a safe-file scanner (VirusTotal) before opening.')
        if not detailed:
            detailed.append('Verify the sender through another channel (phone or official website) before taking action.')

    # URL-specific guidance
    if payload_type == 'url' or mode == 'url':
        if signals['lookalike']:
            detailed.append('Compare the domain spelling carefully; small character swaps and homoglyphs indicate impersonation.')
        if signals['redirect']:
            detailed.append('Inspect the redirect chain in a link-expansion tool; do not enter credentials on the destination site.')
        if not detailed:
            detailed.append('Open links only from your browser’s address bar or official app, not from message links.')

    # WhatsApp / SMS / Social guidance
    if payload_type in ('whatsapp', 'sms', 'social') or mode in ('whatsapp', 'sms'):
        if signals['otp']:
            detailed.append('Do NOT provide OTPs or confirmation codes to anyone claiming support or requests — legitimate services never ask.')
        if signals['emotional']:
            detailed.append('Do not call any phone numbers in the message; verify the claim from the company’s official contact.')
        if not detailed:
            detailed.append('Block the sender and report the conversation to the platform (WhatsApp/Telegram/SMS provider).')

    # AI-generated specific
    if signals['ai_like']:
        detailed.append('Treat overly generic or formulaic language with suspicion; verify the sender’s identity through official channels.')

    # Tailor for bank/financial wording
    if signals['bank_words']:
        detailed.append('If the message asks to transfer money or confirm payments, call the institution using a known number before acting.')

    # Add long-term safety tips
    long_term.append('Use unique passwords and enable two-factor authentication on important accounts.')
    long_term.append('Never reuse passwords across services; use a password manager for convenience and security.')
    if user_type and user_type.lower() in ('elder', 'student'):
        long_term.append('If you are unsure, ask a trusted family member or IT support before taking action.')

    # Make flattened list for compatibility with existing frontend expecting list[str]
    flattened: List[str] = []
    flattened.append(immediate)
    for d in detailed:
        flattened.append(d)
    flattened.append('Long-term:')
    for l in long_term:
        flattened.append(l)

    return {
        'severity_tag': severity['tag'],
        'severity_color': severity['color'],
        'immediate_action': immediate,
        'detailed_actions': detailed,
        'long_term': long_term,
        'flattened': flattened
    }
