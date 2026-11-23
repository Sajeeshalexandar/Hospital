from django.core.management.base import BaseCommand
from django.core.management.color import no_style
from django.db import connection
from django.apps import apps


class Command(BaseCommand):
    help = "Resets database primary key sequences (critical for PostgreSQL after loaddata or manual imports)"

    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE("Checking and resetting database sequences..."))
        sequence_sql = connection.ops.sequence_reset_sql(no_style(), apps.get_models())
        if not sequence_sql:
            self.stdout.write(self.style.SUCCESS("No sequences need reset (database does not use explicit sequences, e.g. SQLite)."))
            return

        with connection.cursor() as cursor:
            for sql in sequence_sql:
                cursor.execute(sql)

        self.stdout.write(self.style.SUCCESS(f"Successfully synchronized {len(sequence_sql)} database sequence(s)."))
