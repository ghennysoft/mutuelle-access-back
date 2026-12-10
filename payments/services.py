from decimal import Decimal, ROUND_HALF_UP
from uuid import uuid4
from django.db import transaction
from django.core.exceptions import ValidationError


CHARGE_RATE    = Decimal("0.65")
PLATFORM_RATE  = Decimal("0.20")
AGENT_RATE     = Decimal("0.12")
MANAGER_RATE   = Decimal("0.03")


def _q(v):
    return Decimal(v).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _gen_ref(prefix):
    return f"{prefix}-{uuid4().hex[:8].upper()}"


def _split(amount):
    amount = Decimal(amount)
    return {
        "charge_amount":      _q(amount * CHARGE_RATE),
        "platform_amount":    _q(amount * PLATFORM_RATE),
        "agent_commission":   _q(amount * AGENT_RATE),
        "manager_commission": _q(amount * MANAGER_RATE),
    }


# ------------------------------------------------------------------ PAIEMENT
@transaction.atomic
def process_payment(*, agent_user, client, amount, subscription=None,
                    method="cash", created_by=None):
    """
    Paiement d'assurance par un client, effectué par un agent.
    Effets :
      - agent.solde  : - amount + agent_commission
      - manager.solde: + manager_commission (si manager)
      - Payment créé avec la répartition figée
      - PaymentHistory(PAYMENT) créé
    """
    from .models import Agent, Payment, PaymentHistory

    amount = _q(amount)
    if amount <= 0:
        raise ValidationError({"amount": "Le montant doit être supérieur à zéro."})

    try:
        agent = Agent.objects.select_for_update().get(user=agent_user)
    except Agent.DoesNotExist:
        raise ValidationError({"agent": "Vous n'êtes pas enregistré comme agent."})

    if agent.solde < amount:
        raise ValidationError({
            "solde": f"Solde insuffisant ({agent.solde} disponible, {amount} requis)."
        })

    split = _split(amount)
    old_solde = agent.solde

    # 1. On débite le montant complet, on recrédite la commission
    agent.solde = agent.solde - amount + split["agent_commission"]
    agent.save(update_fields=["solde", "updated_at"])

    # 2. Commission manager
    manager = agent.manager
    if manager:
        manager.solde = manager.solde + split["manager_commission"]
        manager.save(update_fields=["solde", "updated_at"])

    # 3. Payment
    payment = Payment.objects.create(
        reference=created_by and _gen_ref("PM") or _gen_ref("PM"),
        client=client,
        agent=agent,
        manager=manager,
        subscription=subscription,
        amount=amount,
        method=method,
        status="paid",
        created_by=created_by or agent_user,
        **split,
    )

    # 4. Ledger
    PaymentHistory.objects.create(
        agent=agent_user,
        manager=manager.user if manager else None,
        client=client,
        action="PAYMENT",
        amount=amount,
        old_solde=old_solde,
        new_solde=agent.solde,
        reference=payment,
    )
    return payment


# ------------------------------------------------------------------- DÉPÔTS
@transaction.atomic
def process_deposit(*, initiated_by, beneficiary, amount, source, method="cash", note=""):
    from .models import Agent, Deposit, PaymentHistory

    amount = _q(amount)
    if amount <= 0:
        raise ValidationError({"amount": "Le montant doit être supérieur à zéro."})

    role = initiated_by.role

    # -------- Règles strictes (aucun auto-crédit) --------
    if source == 'admin_to_manager':
        if role not in ('admin', 'staff'):
            raise ValidationError({"source": "Seul un admin peut créditer un manager."})
        if beneficiary.user.role != 'manager':
            raise ValidationError({"beneficiary": "Le bénéficiaire doit être un manager."})

    elif source == 'manager_to_agent':
        if role != 'manager':
            raise ValidationError({"source": "Seul un manager peut créditer un agent."})
        if beneficiary.user.role != 'agent':
            raise ValidationError({"beneficiary": "Le bénéficiaire doit être un agent."})
        if beneficiary.manager is None or beneficiary.manager.user_id != initiated_by.id:
            raise ValidationError({"beneficiary": "Cet agent n'est pas sous votre responsabilité."})
        # Manager ne peut PAS s'auto-créditer : son solde vient uniquement de l'admin
        if beneficiary.user_id == initiated_by.id:
            raise ValidationError({"beneficiary": "Auto-crédit interdit."})
        try:
            manager_agent = Agent.objects.select_for_update().get(user=initiated_by)
        except Agent.DoesNotExist:
            raise ValidationError({"initiated_by": "Profil manager introuvable."})
        if manager_agent.solde < amount:
            raise ValidationError({
                "solde": f"Solde manager insuffisant ({manager_agent.solde})."
            })
    else:
        raise ValidationError({"source": "Source invalide."})

    # Crédit du bénéficiaire
    beneficiary = Agent.objects.select_for_update().get(pk=beneficiary.pk)
    old_b = beneficiary.solde
    beneficiary.solde = old_b + amount
    beneficiary.save(update_fields=["solde", "updated_at"])

    # Débit du manager si c'est un transfert vers agent
    if source == 'manager_to_agent':
        manager_agent = Agent.objects.select_for_update().get(user=initiated_by)
        old_m = manager_agent.solde
        manager_agent.solde = old_m - amount
        manager_agent.save(update_fields=["solde", "updated_at"])
        PaymentHistory.objects.create(
            agent=initiated_by, action="DEPOT", amount=amount,
            old_solde=old_m, new_solde=manager_agent.solde,
        )

    PaymentHistory.objects.create(
        agent=beneficiary.user, action="DEPOT", amount=amount,
        old_solde=old_b, new_solde=beneficiary.solde,
    )

    return Deposit.objects.create(
        source=source, beneficiary=beneficiary, initiated_by=initiated_by,
        amount=amount, old_solde=old_b, new_solde=beneficiary.solde,
        reference=_gen_ref("DP"), method=method, note=note or "",
    )
