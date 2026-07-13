"""Deposit module for handling user deposits."""

from datetime import datetime
from typing import Optional
from enum import Enum


class DepositStatus(Enum):
    """Deposit status enumeration."""
    PENDING = "pending"
    CONFIRMED = "confirmed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class DepositMethod(Enum):
    """Supported deposit methods."""
    BANK_TRANSFER = "bank_transfer"
    CREDIT_CARD = "credit_card"
    CRYPTOCURRENCY = "cryptocurrency"
    PAYPAL = "paypal"


class Deposit:
    """Represents a user deposit transaction."""
    
    def __init__(
        self,
        user_id: str,
        amount: float,
        currency: str,
        method: DepositMethod,
        deposit_id: Optional[str] = None
    ):
        self.deposit_id = deposit_id or self._generate_id()
        self.user_id = user_id
        self.amount = amount
        self.currency = currency
        self.method = method
        self.status = DepositStatus.PENDING
        self.created_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()
        self.transaction_reference = None
        self.notes = ""
    
    def _generate_id(self) -> str:
        """Generate unique deposit ID."""
        import uuid
        return f"DEP-{uuid.uuid4().hex[:8].upper()}"
    
    def confirm(self, transaction_reference: str) -> bool:
        """Confirm the deposit."""
        self.status = DepositStatus.CONFIRMED
        self.transaction_reference = transaction_reference
        self.updated_at = datetime.utcnow()
        return True
    
    def fail(self, reason: str) -> bool:
        """Mark deposit as failed."""
        self.status = DepositStatus.FAILED
        self.notes = reason
        self.updated_at = datetime.utcnow()
        return True
    
    def cancel(self) -> bool:
        """Cancel the deposit."""
        if self.status == DepositStatus.PENDING:
            self.status = DepositStatus.CANCELLED
            self.updated_at = datetime.utcnow()
            return True
        return False
    
    def to_dict(self) -> dict:
        """Convert deposit to dictionary."""
        return {
            "deposit_id": self.deposit_id,
            "user_id": self.user_id,
            "amount": self.amount,
            "currency": self.currency,
            "method": self.method.value,
            "status": self.status.value,
            "transaction_reference": self.transaction_reference,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "notes": self.notes
        }


class DepositManager:
    """Manages deposit operations and storage."""
    
    def __init__(self):
        """Initialize deposit manager."""
        self.deposits = {}  # In-memory storage (replace with DB later)
    
    def create_deposit(
        self,
        user_id: str,
        amount: float,
        currency: str,
        method: DepositMethod
    ) -> Deposit:
        """Create a new deposit."""
        if amount <= 0:
            raise ValueError("Deposit amount must be greater than 0")
        
        deposit = Deposit(user_id, amount, currency, method)
        self.deposits[deposit.deposit_id] = deposit
        return deposit
    
    def get_deposit(self, deposit_id: str) -> Optional[Deposit]:
        """Retrieve a deposit by ID."""
        return self.deposits.get(deposit_id)
    
    def get_user_deposits(self, user_id: str, status: Optional[DepositStatus] = None) -> list:
        """Get all deposits for a user, optionally filtered by status."""
        user_deposits = [d for d in self.deposits.values() if d.user_id == user_id]
        
        if status:
            user_deposits = [d for d in user_deposits if d.status == status]
        
        return sorted(user_deposits, key=lambda d: d.created_at, reverse=True)
    
    def confirm_deposit(self, deposit_id: str, transaction_reference: str) -> bool:
        """Confirm a deposit."""
        deposit = self.get_deposit(deposit_id)
        if not deposit:
            raise ValueError(f"Deposit {deposit_id} not found")
        
        return deposit.confirm(transaction_reference)
    
    def fail_deposit(self, deposit_id: str, reason: str) -> bool:
        """Mark a deposit as failed."""
        deposit = self.get_deposit(deposit_id)
        if not deposit:
            raise ValueError(f"Deposit {deposit_id} not found")
        
        return deposit.fail(reason)
    
    def cancel_deposit(self, deposit_id: str) -> bool:
        """Cancel a pending deposit."""
        deposit = self.get_deposit(deposit_id)
        if not deposit:
            raise ValueError(f"Deposit {deposit_id} not found")
        
        return deposit.cancel()
    
    def get_deposit_stats(self, user_id: str) -> dict:
        """Get deposit statistics for a user."""
        deposits = self.get_user_deposits(user_id)
        
        confirmed = [d for d in deposits if d.status == DepositStatus.CONFIRMED]
        pending = [d for d in deposits if d.status == DepositStatus.PENDING]
        failed = [d for d in deposits if d.status == DepositStatus.FAILED]
        
        total_confirmed = sum(d.amount for d in confirmed)
        total_pending = sum(d.amount for d in pending)
        
        return {
            "total_deposits": len(deposits),
            "confirmed_count": len(confirmed),
            "pending_count": len(pending),
            "failed_count": len(failed),
            "total_confirmed_amount": total_confirmed,
            "total_pending_amount": total_pending
        }
