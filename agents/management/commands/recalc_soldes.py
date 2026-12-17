from decimal import Decimal
from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Sum
from agents.models import Agent
from payments.models import Deposit, Payment


class Command(BaseCommand):
    help = "Recalcule solde et commission_solde depuis Deposit + Payment."

    def add_arguments(self, parser):
        parser.add_argument('--apply', action='store_true',
                            help="Applique les changements (sinon dry-run)")

    @transaction.atomic
    def handle(self, *args, **opts):
        apply = opts['apply']
        total_fixed = 0

        for agent in Agent.objects.all():
            # Dépôts reçus
            dep_in = Deposit.objects.filter(beneficiary=agent) \
                          .aggregate(s=Sum('amount'))['s'] or Decimal('0')

            # Dépôts sortants (si manager qui a transféré)
            dep_out = Deposit.objects.filter(
                source='manager_to_agent',
                initiated_by=agent.user,
            ).aggregate(s=Sum('amount'))['s'] or Decimal('0')

            # Paiements effectués (débit solde)
            paid = Payment.objects.filter(agent=agent) \
                          .aggregate(s=Sum('amount'))['s'] or Decimal('0')

            # Commissions cumulées
            comm_a = Payment.objects.filter(agent=agent) \
                            .aggregate(s=Sum('agent_commission'))['s'] or Decimal('0')
            comm_m = Payment.objects.filter(manager=agent) \
                            .aggregate(s=Sum('manager_commission'))['s'] or Decimal('0')

            new_solde = dep_in - dep_out - paid
            new_comm  = comm_a + comm_m

            changed = (
                agent.solde != new_solde or
                agent.commission_solde != new_comm
            )
            self.stdout.write(
                f"{agent.first_name} {agent.last_name}: "
                f"solde {agent.solde}→{new_solde} | "
                f"comm {agent.commission_solde}→{new_comm}"
                + ("  *" if changed else "")
            )
            if changed:
                total_fixed += 1
                if apply:
                    agent.solde = new_solde
                    agent.commission_solde = new_comm
                    agent.save(update_fields=['solde', 'commission_solde'])

        if apply:
            self.stdout.write(self.style.SUCCESS(f"{total_fixed} agent(s) recalculé(s)."))
        else:
            self.stdout.write(self.style.WARNING(
                f"Dry-run : {total_fixed} agent(s) seraient modifiés. "
                f"Relance avec --apply."
            ))