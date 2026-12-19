from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.db.models.functions import Lower


class UserManager(BaseUserManager):
    use_in_migrations = True

    def get_by_natural_key(self, email):
        return self.get(email=email.strip().lower())

    def create_user(self, email, password=None, **extra):
        if not email:
            raise ValueError("An email address is required.")
        user = self.model(email=email, **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password, **extra):
        for flag in ("is_staff", "is_superuser"):
            if not extra.setdefault(flag, True):
                raise ValueError(f"{flag} is required.")
        return self.create_user(email, password, **extra)


class User(AbstractUser):
    username = None
    email = models.EmailField(unique=True)
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []
    objects = UserManager()

    class Meta:
        constraints = [models.UniqueConstraint(Lower("email"), name="identity_email_lower_unique")]

    def save(self, *args, **kwargs):
        self.email = self.email.strip().lower()
        super().save(*args, **kwargs)


class AuthAttempt(models.Model):
    key = models.CharField(max_length=64, primary_key=True)
    expires = models.DateTimeField(db_index=True)
    count = models.PositiveIntegerField(default=0)


class Factor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, primary_key=True)
    nonce = models.UUIDField()
    last_step = models.BigIntegerField()
    recovery = models.JSONField(default=list)
    reset_digest = models.CharField(max_length=64, blank=True)
    reset_until = models.DateTimeField(null=True)


class FactorPolicy(models.Model):
    business = models.OneToOneField("tenants.Business", primary_key=True, on_delete=models.CASCADE)
    required = models.BooleanField(default=False)


class FactorEvent(models.Model):
    user = models.ForeignKey(User, on_delete=models.PROTECT)
    action = models.CharField(max_length=40)
    occurred_at = models.DateTimeField(auto_now_add=True)
    ticket = models.CharField(max_length=80, blank=True)
    operator = models.CharField(max_length=120, blank=True)
