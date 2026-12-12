from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("memory", "0001_initial"),
    ]

    operations = [
        migrations.AlterField(
            model_name="receipt",
            name="version",
            field=models.CharField(
                blank=True,
                db_comment="Version value assigned to the memory mutation, or null for deletes.",
                default="",
                help_text="Version value assigned to the memory mutation, or null for deletes.",
                max_length=64,
                verbose_name="version",
            ),
            preserve_default=False,
        ),
    ]
