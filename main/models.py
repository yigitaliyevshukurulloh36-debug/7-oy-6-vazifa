from django.db import models
from django.core.validators import FileExtensionValidator, MinValueValidator, MaxValueValidator
from django.contrib.auth.models import User

class Category(models.Model):
    name = models.CharField(max_length=200, unique=True)

    def __str__(self):
        return self.name

    def __repr__(self):
        return f"Pk:{self.pk}. Name:{self.name}"


class Author(models.Model):
    full_name = models.CharField(max_length=255, unique=True)
    address = models.CharField(max_length=255, null=True, blank=True)
    # ustoz tug'ilgan tilini qo'shmadim bu kitob emasku shu sabab !
    # uning orniga bog'lanish uchun manzillar qo'shdim html da chiqarib qo'ydim
    phone = models.CharField(max_length=20, blank=True, null=True)
    telegram = models.CharField(max_length=100, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)

    def __str__(self):
        return self.full_name


class Ad(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2,
                                validators=[MinValueValidator(0)])
    image = models.ImageField(upload_to='images/', null=True, blank=True)
    video = models.FileField(upload_to='videos/', null=True, blank=True,
                             validators=[FileExtensionValidator(['mp4', 'avi', 'mov'])])
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='ads')
    authors = models.ManyToManyField(Author, related_name='ads')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    def __repr__(self):
        return f"Pk:{self.pk}. Name:{self.name}"


class Comment(models.Model):
    text = models.TextField(max_length=500)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    ad = models.ForeignKey(Ad, on_delete=models.CASCADE, related_name='ad_comments')
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    edited = models.BooleanField(default=False)
    likes = models.ManyToManyField(User, related_name='liked_comments', blank=True)

    @property
    def total_likes(self):
        return self.likes.count()

    def __str__(self):
        return self.user.username

    def __repr__(self):
        return f"Pk:{self.pk}. Name:{self.text}"


class AdMark(models.Model):
    ad = models.ForeignKey(Ad, on_delete=models.CASCADE, related_name='ad_marks')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='my_ad_marks')

    # db uchun himoya ustoz bu orqali bitta user da ikki martta yozilib ketmaydi
    # db da biror xatolik bo'lib qolsaham yaxshi va muammo siz b=ishlay veradi shuning uchun 👇
    class Meta:
        unique_together = ('ad', 'user')

    def __str__(self):
        return f"{self.user.username} -> {self.ad.name}"


# domla miyyaga faqat shu keldi boshqa narsalar kelmadi
class Rating(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    ad = models.ForeignKey(Ad, on_delete=models.CASCADE, related_name='ratings')
    value = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )

    class Meta:
        unique_together = ('user', 'ad')

    def __str__(self):
        return f"{self.user} - {self.ad} - {self.value}"