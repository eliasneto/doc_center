from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.core.models import ContentViewSession

TIMEOUT_MINUTES = 5


class Command(BaseCommand):
    help = "Encerra sessoes de visualizacao sem heartbeat nos ultimos 5 minutos."

    def add_arguments(self, parser):
        parser.add_argument(
            "--timeout",
            type=int,
            default=TIMEOUT_MINUTES,
            help="Minutos de inatividade antes de encerrar a sessao (padrao: 5).",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Exibe o que seria encerrado sem salvar.",
        )

    def handle(self, *args, **options):
        timeout = options["timeout"]
        dry_run = options["dry_run"]
        cutoff = timezone.now() - timedelta(minutes=timeout)

        # Sessoes abertas sem heartbeat dentro do timeout
        abandoned = ContentViewSession.objects.filter(
            ended_at__isnull=True,
        ).filter(
            # Ou nao teve nenhum heartbeat e comecou ha mais de `timeout` minutos
            # Ou o ultimo heartbeat foi ha mais de `timeout` minutos
            last_heartbeat_at__lt=cutoff,
        )

        # Tambem encerra sessoes sem nenhum heartbeat que comecaram antes do cutoff
        no_heartbeat = ContentViewSession.objects.filter(
            ended_at__isnull=True,
            last_heartbeat_at__isnull=True,
            started_at__lt=cutoff,
        )

        total = abandoned.count() + no_heartbeat.count()
        self.stdout.write(f"Sessoes abandonadas encontradas: {total}")

        if dry_run:
            self.stdout.write("--dry-run ativo. Nenhuma alteracao salva.")
            return

        now = timezone.now()
        count = 0

        for session in abandoned:
            # Usa o ultimo heartbeat como ponto de encerramento estimado
            estimated_end = session.last_heartbeat_at or session.started_at
            duration = max(0, int((estimated_end - session.started_at).total_seconds()))
            session.ended_at = estimated_end
            session.duration_seconds = duration
            session.is_complete = False
            session.save(update_fields=["ended_at", "duration_seconds", "is_complete"])
            count += 1

        for session in no_heartbeat:
            duration = max(0, int((cutoff - session.started_at).total_seconds()))
            session.ended_at = cutoff
            session.duration_seconds = duration
            session.is_complete = False
            session.save(update_fields=["ended_at", "duration_seconds", "is_complete"])
            count += 1

        self.stdout.write(self.style.SUCCESS(f"{count} sessoes encerradas por timeout."))
