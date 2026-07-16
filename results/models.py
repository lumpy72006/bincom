from django.db import models

# Create your models here.
class State(models.Model):
    state_id = models.PositiveIntegerField(primary_key=True)
    state_name = models.CharField(max_length=50)

    class Meta:
        db_table  = 'states'
        managed = False
        ordering = ['state_name']


class LGA(models.Model):
    uniqueid = models.AutoField(primary_key=True)
    lga_id = models.PositiveIntegerField(unique=True)
    lga_name = models.CharField(max_length=50)
    state_id = models.IntegerField()
    lga_description = models.TextField(blank=True, null=True)
    
    class Meta:
        db_table = 'lga'
        managed = False
        verbose_name = 'LGA'
        verbose_name_plural = 'LGAs'
        ordering = ['lga_name']

    def __str__(self):
        return f"{self.lga_name}"


class Ward(models.Model):
    uniqueid = models.AutoField(primary_key=True)
    ward_id = models.PositiveIntegerField()
    ward_name = models.CharField(max_length=50)
    lga_id = models.IntegerField()
    ward_description = models.TextField(blank=True, null=True)

    class Meta:
        db_table = 'ward'
        managed = False
        ordering = ['ward_name']

    def __str__(self):
        return f"{self.ward_name}"


class PollingUnit(models.Model):
    uniqueid = models.AutoField(primary_key=True)
    polling_unit_id = models.PositiveIntegerField()
    ward_id = models.IntegerField()  # local per-LGA number -- UNRELIABLE, don't filter on this (see uniquewardid)
    uniquewardid = models.IntegerField()  # matches ward.uniqueid -- use this to identify a ward
    lga_id = models.IntegerField()
    polling_unit_number = models.CharField(max_length=50, blank=True, null=True)
    polling_unit_name = models.CharField(max_length=50, blank=True, null=True)
    polling_unit_description = models.TextField(blank=True, null=True)

    class Meta:
        db_table = 'polling_unit'
        managed = False
        ordering = ['polling_unit_name']

    def __str__(self):
        return f"{self.polling_unit_name or f'Polling Unit {self.uniqueid}'}"


class Party(models.Model):
    id = models.AutoField(primary_key=True)
    party_id = models.CharField(max_length=11, unique=True, db_column='partyid')
    party_name = models.CharField(max_length=50, db_column='partyname')

    class Meta:
        db_table = 'party'
        managed = False
        verbose_name_plural = 'Parties'
        ordering = ['party_id']

    def __str__(self):
        return f"{self.party_id}"


class AnnouncedPUResult(models.Model):
    result_id = models.AutoField(primary_key=True)
    polling_unit_uniqueid = models.CharField(max_length=50)
    party_abbreviation = models.CharField(max_length=4)
    party_score = models.IntegerField()
    entered_by_user = models.CharField(max_length=50, blank=True, null=True)
    date_entered = models.DateTimeField(auto_now_add=True)
    user_ip_address = models.CharField(max_length=50)

    class Meta:
        db_table = 'announced_pu_results'
        managed = False
        ordering = ['result_id']

    def __str__(self):
        return f"PU {self.polling_unit_uniqueid} - {self.party_abbreviation}: {self.party_score}"
