# CampusCare presentation questions

## Why does the site use a separate backend?

The browser collects input and displays the response. Laravel checks who made the request, validates the data and writes the change. A student cannot gain administrator permission by changing a button in the browser.

## What happens when I select Submit report?

Vue sends the title, description, category, location and optional photo to the API. Laravel identifies the signed-in reporter, starts the report at Submitted and writes the first history record. It also follows the issue for that reporter and schedules an update after the database transaction commits.

## How can three users see updates without refreshing?

A queue worker publishes the intended recipient IDs through Redis. Socket.IO tells those accounts that something changed. Each browser requests the latest data from the API. That request still has to pass the access policy. The signal itself contains no comment or photo.

## Why store history separately?

One issue has many events. The issue row holds its current status. The history shows who changed it, when and in what order. A second history row does not require copying the report description or location.

## Why is a private note safe from a student?

The server restricts staff notes and omits internal status notes from the student response. Replies inherit their parent's audience. In the three-session run the administrator saw the note, while the student could see the public comment only.

## How is the on-time percentage calculated?

The department's hour target is copied when a technician is assigned. Timed repairs with a recorded target form the denominator. With two repairs taking 48 and 72 hours against a 48-hour target, one meets the deadline. Compliance is 50% and average repair time is 60 hours.

## What does 81.50% coverage mean?

The measured PHP run executed 533 of 654 statements in the application and routes. Browser flows and the live relay have separate checks. The percentage says nothing about the fraction of coursework completed.

## What does the automated demonstration leave open?

It uses separate browser sessions on one machine with test data. The group must verify the deployed address, real devices and classroom network. Each person should explain work they actually completed, show its supporting record and discuss one decision they made.
