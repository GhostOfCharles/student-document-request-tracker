import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:student_document_request_tracker/design_system.dart';
import 'package:student_document_request_tracker/help_page.dart';

void main() {
  Widget wrap(Widget child, {double width = 1000}) => MaterialApp(
    theme: StudentTheme.data,
    home: Scaffold(
      body: Align(
        alignment: Alignment.topCenter,
        child: SizedBox(
          width: width,
          child: SingleChildScrollView(
            padding: const EdgeInsets.all(16),
            child: child,
          ),
        ),
      ),
    ),
  );

  testWidgets('Student Help (S11) renders required topics and filters search', (
    tester,
  ) async {
    await tester.pumpWidget(wrap(const HelpPage(staff: false), width: 320));

    expect(find.text('Help & Support Guide'), findsOneWidget);
    expect(find.text('How to Request a Document'), findsOneWidget);
    expect(
      find.text('How to Upload Requirements & Accepted File Types'),
      findsOneWidget,
    );
    expect(find.text('Payment Evidence Instructions'), findsOneWidget);
    expect(find.text('How to Correct a Request'), findsOneWidget);
    expect(find.text('How to Cancel a Request'), findsOneWidget);
    expect(find.text('How to Claim a Document'), findsOneWidget);
    expect(find.text('Contact Support'), findsOneWidget);

    await tester.enterText(find.byType(TextField), 'cancel');
    await tester.pumpAndSettle();

    expect(find.text('How to Cancel a Request'), findsOneWidget);
    expect(find.text('How to Claim a Document'), findsNothing);

    await tester.enterText(find.byType(TextField), 'nonexistent-topic-xyz');
    await tester.pumpAndSettle();
    expect(find.text('No matching help topics'), findsOneWidget);
  });

  testWidgets('Staff Help (T11) renders operational and recovery guides', (
    tester,
  ) async {
    await tester.pumpWidget(wrap(const HelpPage(staff: true), width: 1200));

    expect(find.text('Staff Help & Support'), findsOneWidget);
    expect(
      find.text('Request Processing Guide & Status Definitions'),
      findsOneWidget,
    );
    expect(
      find.text('How to Review Requirements & Verify Payment Evidence'),
      findsOneWidget,
    );
    expect(find.text('How to Request Corrections'), findsOneWidget);
    expect(
      find.text('How to Add, Edit & Publish Document Services'),
      findsOneWidget,
    );
    expect(find.text('How to Generate Daily Summaries'), findsOneWidget);
    expect(find.text('Automation Failure & Recovery Guide'), findsOneWidget);
    expect(find.text('Contact Technical Support'), findsOneWidget);
  });
}
