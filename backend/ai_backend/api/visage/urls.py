from django.urls import path
from . import views

app_name = 'visage'

urlpatterns = [
    path('detect/', views.FaceDetectionView.as_view(), name='detect_faces'),
    path('add-known-face/', views.AddKnownFaceView.as_view(), name='add_known_face'),
    path('known-faces/', views.KnownFaceView.as_view(), name='known_faces_list'),
    path('known-faces/<int:face_id>/', views.KnownFaceView.as_view(), name='known_face_detail'),
]