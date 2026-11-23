import 'package:flutter/material.dart';

import 'design_system.dart';

class _HelpTopic {
  final String title;
  final IconData icon;
  final String summary;
  final List<String> points;
  const _HelpTopic({
    required this.title,
    required this.icon,
    required this.summary,
    required this.points,
  });

  bool matches(String query) {
    if (query.isEmpty) return true;
    final needle = query.toLowerCase();
    return title.toLowerCase().contains(needle) ||
        summary.toLowerCase().contains(needle) ||
        points.any((p) => p.toLowerCase().contains(needle));
  }
}

class HelpPage extends StatefulWidget {
  final bool staff;
  const HelpPage({super.key, required this.staff});

  @override
  State<HelpPage> createState() => _HelpPageState();
}

class _HelpPageState extends State<HelpPage> {
  final TextEditingController _searchController = TextEditingController();
  String _query = '';

  static const _studentTopics = <_HelpTopic>[
    _HelpTopic(
      title: 'How to Request a Document',
      icon: Icons.post_add_rounded,
      summary:
          'Browse published document services, review requirements, and submit a tracked request.',
      points: [
        'Open Services from the menu to inspect available certificates and records.',
        'Review processing days, eligibility instructions, and payment requirements before starting.',
        'Complete all required fields, attach supporting files, and submit to receive a tracking number (e.g., SDRT-2026-000001).',
      ],
    ),
    _HelpTopic(
      title: 'How to Upload Requirements & Accepted File Types',
      icon: Icons.upload_file_outlined,
      summary:
          'Evidence files are validated server-side and stored privately outside public web folders.',
      points: [
        'Accepted formats: PDF (.pdf), JPEG (.jpg, .jpeg), and PNG (.png).',
        'Maximum file size: 5 MiB (5,242,880 bytes) per uploaded file.',
        'Files are checked by file signature and parser limits; encrypted PDFs or mismatched extensions are rejected.',
      ],
    ),
    _HelpTopic(
      title: 'Request Status Explanations',
      icon: Icons.timeline_rounded,
      summary:
          'Track where your request sits in the registrar workflow from submission to completion.',
      points: [
        'Submitted: Received by the system and awaiting registrar review.',
        'Under Review: Registrar staff is checking your answers, attachments, and payment evidence.',
        'Needs Correction: Staff requested updates to specific fields or files; edit and resubmit.',
        'Processing: Requirements verified and document preparation is underway.',
        'Ready for Release: Document is prepared and awaiting handover at the Registrar Office.',
        'Released: Handover confirmed by staff; acknowledge receipt in the portal to mark Completed.',
        'Rejected / Cancelled: Terminal states where no further processing occurs.',
      ],
    ),
    _HelpTopic(
      title: 'Payment Evidence Instructions',
      icon: Icons.receipt_long_outlined,
      summary:
          'Fee-based services require a payment reference number and receipt image or PDF.',
      points: [
        'Check the service details for the fee amount and official payment instructions.',
        'Enter the payment reference number and upload a clear receipt scan (PDF, JPEG, or PNG).',
        'Approval for processing is gated until registrar staff marks your current revision payment as Verified.',
      ],
    ),
    _HelpTopic(
      title: 'How to Correct a Request',
      icon: Icons.edit_note_rounded,
      summary:
          'When staff flags items for correction, resubmit only the affected entries.',
      points: [
        'Open the request showing Needs Correction and review the staff instructions.',
        'Update the flagged answers or replace the flagged attachment/receipt.',
        'Resubmitting creates a new immutable revision while preserving earlier evidence for audit history.',
      ],
    ),
    _HelpTopic(
      title: 'How to Cancel a Request',
      icon: Icons.cancel_outlined,
      summary:
          'Students may cancel an active request before processing begins.',
      points: [
        'Cancellation is available while a request is in Submitted or Under Review status.',
        'Open the request detail page, choose Cancel Request, provide a reason, and confirm.',
        'Requests in Needs Correction, Processing, Ready for Release, or Released cannot be cancelled.',
      ],
    ),
    _HelpTopic(
      title: 'How to Claim a Document',
      icon: Icons.verified_outlined,
      summary:
          'Collect your prepared document and confirm receipt in the tracker.',
      points: [
        'Watch Notifications or Requests for Ready for Release status.',
        'Claim the physical document at the University Registrar Office with valid student identification.',
        'Once staff marks the request Released, open the request and click Acknowledge Receipt to complete it.',
      ],
    ),
    _HelpTopic(
      title: 'Contact Support',
      icon: Icons.support_agent_outlined,
      summary:
          'Reach the Registrar Office for document questions or technical sign-in assistance.',
      points: [
        'Registrar Counter: University Registrar Office • Window 1–3 (Monday–Friday, 8:00 AM–5:00 PM).',
        'Email Inquiries: registrar-support@university.example.test (include your tracking number, never your password).',
        'Password & Account Issues: Update email/phone under My account or request a staff password reset in person.',
      ],
    ),
  ];

  static const _staffTopics = <_HelpTopic>[
    _HelpTopic(
      title: 'Request Processing Guide & Status Definitions',
      icon: Icons.assignment_turned_in_outlined,
      summary:
          'Follow the enforced state machine when advancing student document requests.',
      points: [
        'Submitted → Under Review: Open a request from the queue and click Begin Review.',
        'Under Review → Processing: Confirm all requirements (and verified payment if required) via Approve.',
        'Processing → Ready for Release → Released: Mark prepared documents ready, then confirm physical handover.',
        'Under Review → Needs Correction / Rejected: Issue targeted corrections or reject with a clear reason.',
      ],
    ),
    _HelpTopic(
      title: 'How to Review Requirements & Verify Payment Evidence',
      icon: Icons.fact_check_outlined,
      summary:
          'Inspect immutable revision snapshots, uploaded files, and fee receipts before approval.',
      points: [
        'Open attachments via the secure document cards; files stream only to authorized sessions.',
        'For fee-based services, record a Payment Review outcome (Verified, Needs Correction, or Rejected) on the current revision.',
        'The backend blocks approval to Processing until the latest revision has a Verified payment review.',
      ],
    ),
    _HelpTopic(
      title: 'How to Request Corrections',
      icon: Icons.rule_folder_outlined,
      summary:
          'Guide students to fix incomplete entries without losing earlier submission history.',
      points: [
        'Use Request Correction from Under Review, select the affected requirements or payment fields, and enter instructions.',
        'Each correction extends the due window once and preserves prior revisions read-only.',
        'When the student resubmits, the request returns to Under Review for fresh verification.',
      ],
    ),
    _HelpTopic(
      title: 'How to Add, Edit & Publish Document Services',
      icon: Icons.tune_rounded,
      summary:
          'Manage versioned service templates and dynamic requirements without altering past requests.',
      points: [
        'Requires the service-management permission (can_manage_services).',
        'Create or edit a Draft version in Services, configure fields (text, select, date, checkbox, file), and inspect it in Preview (T06).',
        'Publishing locks that version immutably in MySQL; existing requests remain pinned to their submission version.',
      ],
    ),
    _HelpTopic(
      title: 'How to Generate Daily Summaries',
      icon: Icons.summarize_outlined,
      summary:
          'Monitor daily registrar workload using Asia/Manila 17:00 snapshots.',
      points: [
        'The dedicated scheduler generates the daily pending request summary automatically at 17:00 Asia/Manila.',
        'In Automation monitoring, staff can inspect today’s counts or trigger Regenerate current local date when authorized.',
        'Historical summary dates remain preserved and cannot be retroactively overwritten.',
      ],
    ),
    _HelpTopic(
      title: 'Automation Failure & Recovery Guide',
      icon: Icons.build_circle_outlined,
      summary:
          'Handle transient retries, permanent failures, and scheduler restarts safely.',
      points: [
        'Transient failures retry automatically up to 3 attempts with bounded backoff.',
        'Jobs exhausting retries transition to failed_permanently and surface under Automation monitoring.',
        'Inspect safe error codes and attempt logs, then choose Retry (up to 2 manual cycles) or Resolve manually with a note.',
      ],
    ),
    _HelpTopic(
      title: 'Contact Technical Support',
      icon: Icons.engineering_outlined,
      summary:
          'Escalate infrastructure, database, or scheduler issues to the system maintainer.',
      points: [
        'Registrar Operational Questions: Coordinate with the Registrar Office Lead.',
        'Technical & Infrastructure Escalation: Contact the designated project maintainer with the API trace_id or job ID (never share .env secrets or session cookies).',
        'Runbook Reference: Consult deploy/README.md for service restart and paired backup/restore procedures.',
      ],
    ),
  ];

  @override
  void dispose() {
    _searchController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final topics = widget.staff ? _staffTopics : _studentTopics;
    final filtered = topics.where((t) => t.matches(_query)).toList();

    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        StudentPageHeader(
          title: widget.staff
              ? 'Staff Help & Support'
              : 'Help & Support Guide',
          subtitle: widget.staff
              ? 'Procedures for reviewing requests, verifying payments, managing services, and handling automation recovery.'
              : 'Guidance on submitting document requests, uploading evidence, tracking statuses, and claiming documents.',
        ),
        StudentSectionCard(
          child: TextField(
            controller: _searchController,
            onChanged: (value) => setState(() => _query = value.trim()),
            decoration: InputDecoration(
              labelText: 'Search help topics',
              hintText: widget.staff
                  ? 'Search payment review, services, daily summary, recovery...'
                  : 'Search file types, statuses, payment, correction, cancel...',
              prefixIcon: const Icon(Icons.search_rounded),
              suffixIcon: _query.isEmpty
                  ? null
                  : IconButton(
                      tooltip: 'Clear search',
                      onPressed: () {
                        _searchController.clear();
                        setState(() => _query = '');
                      },
                      icon: const Icon(Icons.close_rounded),
                    ),
            ),
          ),
        ),
        const SizedBox(height: StudentSpace.sectionGap),
        if (filtered.isEmpty)
          StudentSectionCard(
            child: StudentEmptyState(
              title: 'No matching help topics',
              message:
                  'Try another keyword such as payment, status, upload, or support.',
              icon: Icons.help_outline_rounded,
            ),
          )
        else
          for (var i = 0; i < filtered.length; i++) ...[
            StudentSectionCard(
              title: filtered[i].title,
              icon: filtered[i].icon,
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    filtered[i].summary,
                    style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                      color: StudentColors.muted,
                    ),
                  ),
                  const SizedBox(height: StudentSpace.itemGap),
                  for (final point in filtered[i].points)
                    Padding(
                      padding: const EdgeInsets.only(bottom: StudentSpace.tight),
                      child: Row(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          const Padding(
                            padding: EdgeInsets.only(top: 6, right: 10),
                            child: Icon(
                              Icons.circle,
                              size: 6,
                              color: StudentColors.primary,
                            ),
                          ),
                          Expanded(
                            child: Text(
                              point,
                              style: Theme.of(context).textTheme.bodyMedium,
                            ),
                          ),
                        ],
                      ),
                    ),
                ],
              ),
            ),
            if (i != filtered.length - 1)
              const SizedBox(height: StudentSpace.compact),
          ],
      ],
    );
  }
}
