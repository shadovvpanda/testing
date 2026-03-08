"""
Seed the database with sample data for usability testing.

Usage:
  python manage.py seed_data           # Add data only if tables are empty
  python manage.py seed_data --clear   # Remove seeded data then reseed (users kept)

Logins after seeding:
  admin / admin   (staff)
  alice / demo
  bob / demo
"""
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone
from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile

# Minimal 1x1 grey PNG for placeholder images
MINIMAL_PNG_BYTES = (
    b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde"
    b"\x00\x00\x00\x0cIDATx\x9cc\xf8\xcf\xc0\x00\x00\x00\x03\x00\x01\x00\x18\xdd\x8d\xb4\x00\x00\x00\x00IEND\xaeB`\x82"
)


class Command(BaseCommand):
    help = "Prefill the database with sample data for testing."

    def add_arguments(self, parser):
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Clear existing seeded data (except users) before seeding.",
        )

    def handle(self, *args, **options):
        User = get_user_model()
        now = timezone.now()

        # ----- Users -----
        self.stdout.write("Seeding users...")
        admin_user, _ = User.objects.get_or_create(
            username="admin",
            defaults={
                "email": "admin@example.com",
                "is_staff": True,
                "is_superuser": True,
            },
        )
        if not admin_user.password or admin_user.password == "!":
            admin_user.set_password("admin")
            admin_user.save()
        self.stdout.write(self.style.SUCCESS("  admin (staff)"))

        for username, email in [("alice", "alice@example.com"), ("bob", "bob@example.com")]:
            user, _ = User.objects.get_or_create(
                username=username,
                defaults={"email": email},
            )
            if not user.password or user.password == "!":
                user.set_password("demo")
                user.save()
            self.stdout.write(self.style.SUCCESS(f"  {username}"))
        users = list(User.objects.filter(username__in=["admin", "alice", "bob"]))

        # ----- Notices -----
        from notices.models import Notice

        if options["clear"]:
            Notice.objects.all().delete()
        if not Notice.objects.exists():
            self.stdout.write("Seeding notices...")
            Notice.objects.bulk_create([
                Notice(
                    title="Annual Maintenance Schedule 2025",
                    body="Please find attached the maintenance schedule for the coming year. Key dates: lift servicing in March, water tank cleaning in June.",
                    pinned=True,
                    status=Notice.PUBLISHED,
                    author=admin_user,
                ),
                Notice(
                    title="Clubhouse Booking Rules",
                    body="The clubhouse can be booked for private events. Please contact the office at least 7 days in advance. A refundable deposit is required.",
                    pinned=True,
                    status=Notice.PUBLISHED,
                    author=admin_user,
                ),
                Notice(
                    title="Parking Decal Renewal",
                    body="Residents are requested to renew their parking decals by the end of this month. Visit the office with your vehicle registration.",
                    pinned=False,
                    status=Notice.PUBLISHED,
                    author=admin_user,
                ),
                Notice(
                    title="Draft: New Gym Timings",
                    body="Proposed new gym timings will be 6 AM to 10 PM on weekdays. Feedback welcome.",
                    pinned=False,
                    status=Notice.DRAFT,
                    author=admin_user,
                ),
            ])
            self.stdout.write(self.style.SUCCESS("  notices created"))

        # ----- Meetings -----
        from meetings.models import Meeting

        if options["clear"]:
            Meeting.objects.all().delete()
        if not Meeting.objects.exists():
            self.stdout.write("Seeding meetings...")
            agenda = "Review of previous year's financial audit\nApproval of budget for next quarter\nElection of water committee members\nAny other business"
            Meeting.objects.create(
                title="Annual General Meeting",
                category=Meeting.GENERAL_BODY,
                scheduled_at=now + timedelta(days=14),
                end_at=now + timedelta(days=14, hours=2),
                location="Clubhouse",
                description=agenda,
                status=Meeting.PUBLISHED,
                created_by=admin_user,
            )
            Meeting.objects.create(
                title="Water Committee Meeting",
                category=Meeting.WATER_COMMITTEE,
                scheduled_at=now + timedelta(days=21),
                end_at=now + timedelta(days=21, hours=1),
                location="Zoom",
                description="Discussion on borewell maintenance\nNew connection requests",
                status=Meeting.PUBLISHED,
                created_by=admin_user,
            )
            Meeting.objects.create(
                title="Management Committee (Draft)",
                category=Meeting.MANAGEMENT,
                scheduled_at=now + timedelta(days=30),
                location="Office",
                description="Internal review",
                status=Meeting.DRAFT,
                created_by=admin_user,
            )
            self.stdout.write(self.style.SUCCESS("  meetings created"))

        # ----- FAQ -----
        from faq.models import FAQ

        if options["clear"]:
            FAQ.objects.all().delete()
        if not FAQ.objects.exists():
            self.stdout.write("Seeding FAQs...")
            faqs_data = [
                ("General", "How do I pay my maintenance bill?", "You can pay online via the resident portal, or at the office by cash/cheque. UPI is also accepted at the office."),
                ("General", "What are the society office hours?", "The office is open Monday–Saturday, 9 AM to 6 PM. Closed on public holidays."),
                ("Maintenance", "Who do I contact for plumbing issues?", "Call the plumber (Ravi) on the number listed under Quick Contacts. For emergencies after hours, contact security."),
                ("Maintenance", "How do I report a lift fault?", "Use the intercom inside the lift or call security (Ext. 101). Do not use the lift if it is stuck."),
                ("Billing & Payments", "When is the maintenance due?", "Maintenance is due by the 5th of every month. Late fees may apply after the 10th."),
                ("Billing & Payments", "Can I get a duplicate receipt?", "Yes. Visit the office or request one from the portal. There is no charge for the first duplicate."),
                ("Security", "How do I register a visitor?", "Visitors can be pre-registered via the app or by calling security. Walk-in visitors need to show ID at the gate."),
                ("Security", "What are the gate timings?", "The main gate is open 24/7. Pedestrian gate closes at 11 PM and opens at 5 AM."),
            ]
            for i, (cat, q, a) in enumerate(faqs_data):
                FAQ.objects.create(question=q, answer=a, category=cat, order=i)
            self.stdout.write(self.style.SUCCESS("  FAQs created"))

        # ----- Polls -----
        from polls.models import Poll, PollOption

        if options["clear"]:
            Poll.objects.all().delete()  # cascades to PollOption and PollVote
        if not Poll.objects.exists():
            self.stdout.write("Seeding polls...")
            poll = Poll.objects.create(
                title="Preferred clubhouse renovation",
                description="Which upgrade would you like the society to prioritise?",
                start_at=now - timedelta(days=1),
                end_at=now + timedelta(days=13),
                created_by=admin_user,
            )
            for text in ["New flooring", "Better lighting", "AC in main hall", "No change"]:
                PollOption.objects.create(poll=poll, text=text)
            # Optional: one more poll (past) to test carousel if multiple
            poll2 = Poll.objects.create(
                title="Monthly feedback (last month)",
                description="How satisfied were you with maintenance last month?",
                start_at=now - timedelta(days=40),
                end_at=now - timedelta(days=10),
                created_by=admin_user,
            )
            for text in ["Very satisfied", "Satisfied", "Neutral", "Could improve"]:
                PollOption.objects.create(poll=poll2, text=text)
            self.stdout.write(self.style.SUCCESS("  polls created"))

        # ----- Forum -----
        from forum.models import Topic, Thread, Reply

        if options["clear"]:
            Reply.objects.all().delete()
            Thread.objects.all().delete()
            Topic.objects.all().delete()
        if not Topic.objects.exists():
            self.stdout.write("Seeding forum...")
            t1 = Topic.objects.create(name="General", slug="general", description="General discussions for residents.")
            t2 = Topic.objects.create(name="Maintenance", slug="maintenance", description="Report issues and discuss maintenance.")
            t3 = Topic.objects.create(name="Events", slug="events", description="Society events and get-togethers.")
            thread1 = Thread.objects.create(topic=t1, title="Welcome new residents!", author=admin_user, pinned=True)
            Reply.objects.create(thread=thread1, author=admin_user, body="Welcome to the society. Please read the notice board and FAQ for common queries.")
            thread2 = Thread.objects.create(topic=t1, title="Noise after 10 PM", author=users[1])
            Reply.objects.create(thread=thread2, author=admin_user, body="Please keep noise levels down after 10 PM as per society rules. Contact security if there is a disturbance.")
            Thread.objects.create(topic=t2, title="Lift not stopping at floor 3", author=users[2])
            self.stdout.write(self.style.SUCCESS("  forum created"))

        # ----- Documents (placeholder file) -----
        from documents.models import Document

        if options["clear"]:
            Document.objects.all().delete()
        if not Document.objects.exists():
            self.stdout.write("Seeding documents...")
            pdf_placeholder = ContentFile(b"%PDF-1.4 placeholder\n", name="placeholder.pdf")
            Document.objects.create(
                title="Society Bye-Laws",
                description="Complete bye-laws and rules of the society.",
                file=pdf_placeholder,
                category="Policies",
                access_level=Document.ACCESS_PUBLIC,
                uploaded_by=admin_user,
            )
            Document.objects.create(
                title="Maintenance Payment Form",
                description="Form for manual maintenance payment at the office.",
                file=ContentFile(b"Placeholder form content\n", name="form.pdf"),
                category="Forms",
                access_level=Document.ACCESS_PUBLIC,
                uploaded_by=admin_user,
            )
            self.stdout.write(self.style.SUCCESS("  documents created"))

        # ----- Member questions -----
        from questions.models import MemberQuestion

        if options["clear"]:
            MemberQuestion.objects.all().delete()
        if not MemberQuestion.objects.exists():
            self.stdout.write("Seeding member questions...")
            MemberQuestion.objects.create(
                author=users[1],
                question="Can we have a separate area for bicycle parking?",
                status=MemberQuestion.PENDING,
            )
            MemberQuestion.objects.create(
                author=users[2],
                question="What is the process to get NOC for sale of flat?",
                status=MemberQuestion.ANSWERED,
                answer="Please submit an application to the office with sale documents. The management committee will issue NOC within 2 weeks.",
                answered_at=now,
            )
            self.stdout.write(self.style.SUCCESS("  member questions created"))

        # ----- Notifications -----
        from notifications.models import Notification

        if options["clear"]:
            Notification.objects.all().delete()
        if not Notification.objects.filter(user=admin_user).exists():
            self.stdout.write("Seeding notifications...")
            Notification.objects.create(
                user=admin_user,
                title="New member question",
                message="Alice asked: Can we have a separate area for bicycle parking?",
                read=False,
                link="/admin/questions/memberquestion/",
            )
            Notification.objects.create(
                user=users[1],
                title="Maintenance due",
                message="Your maintenance for this month is due by the 5th.",
                read=False,
                link="/documents/",
            )
            self.stdout.write(self.style.SUCCESS("  notifications created"))

        # ----- Gallery (placeholder image) -----
        from core.models import GalleryImage

        if options["clear"]:
            GalleryImage.objects.all().delete()
        if not GalleryImage.objects.exists():
            self.stdout.write("Seeding gallery...")
            img = ContentFile(MINIMAL_PNG_BYTES, name="placeholder.png")
            GalleryImage.objects.create(
                image=img,
                title="Society event 2024",
                caption="Annual day celebration.",
                order=0,
                is_visible=True,
                uploaded_by=admin_user,
            )
            GalleryImage.objects.create(
                image=ContentFile(MINIMAL_PNG_BYTES, name="placeholder2.png"),
                title="Clubhouse",
                caption="Main hall.",
                order=1,
                is_visible=True,
                uploaded_by=admin_user,
            )
            self.stdout.write(self.style.SUCCESS("  gallery created"))

        self.stdout.write(self.style.SUCCESS("\nSeed complete. You can log in as admin / admin or alice / demo, bob / demo."))
