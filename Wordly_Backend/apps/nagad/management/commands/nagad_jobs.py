import time

from django.core.management.base import BaseCommand

from apps.nagad import jobs


class Command(BaseCommand):
    help = 'Runs nagad-renewal-reminders and nagad-renewals once, or every 15 minutes with --loop.'

    def add_arguments(self, parser):
        parser.add_argument('--loop', action='store_true', help='Keep running, every --every minutes.')
        parser.add_argument('--every', type=int, default=15)
        parser.add_argument('--job', choices=sorted(jobs.JOBS), help='Run only this job.')

    def handle(self, *args, **options):
        names = [options['job']] if options['job'] else ['nagad-renewal-reminders', 'nagad-renewals']
        while True:
            for name in names:
                ran, result = jobs.run(name)
                self.stdout.write(f'{name}: ran={ran} result={result}')
            if not options['loop']:
                return
            time.sleep(options['every'] * 60)
