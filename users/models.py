from django.db import models

# Create your models here.
class UserRegistrationModel(models.Model):
    name = models.CharField(max_length=100)
    loginid = models.CharField(unique=True, max_length=100)
    password = models.CharField(max_length=100)
    mobile = models.CharField(unique=True, max_length=100)
    email = models.CharField(unique=True, max_length=100)
    locality = models.CharField(max_length=100)
    address = models.CharField(max_length=1000)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    status = models.CharField(max_length=100)

    def __str__(self):
        return self.loginid

    class Meta:
        db_table = 'UserRegistrations'


class BlockchainBlock(models.Model):
    index = models.IntegerField(unique=True)
    timestamp = models.CharField(max_length=100)
    data = models.JSONField()
    previous_hash = models.CharField(max_length=256)
    hash = models.CharField(max_length=256)

    class Meta:
        db_table = 'BlockchainBlocks'
        ordering = ['index']

    def __str__(self):
        return f"Block {self.index}"

    def to_dict(self):
        return {
            "index": self.index,
            "timestamp": self.timestamp,
            "data": self.data,
            "previous_hash": self.previous_hash,
            "hash": self.hash,
        }