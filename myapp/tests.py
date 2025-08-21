from django.test import TestCase

# Create your tests here.
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth.models import User
from myapp.models import BlogPost, Comment
from rest_framework.authtoken.models import Token
from django.urls import reverse

class BlogPostAPITestCase(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password123')
        self.token = Token.objects.create(user=self.user)
        self.api_authentication()

        self.post = BlogPost.objects.create(
            title='First Blog',
            content='This is the first blog post.',
            author=self.user
        )

    def api_authentication(self):
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.token.key)

    def test_create_blog_post(self):
        data = {
            "title": "New Blog Post",
            "content": "Content for the new post.",
            "author": self.user.id
        }
        response = self.client.post('/api/blog_posts/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_list_blog_posts(self):
        response = self.client.get('/api/blog_posts/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_update_blog_post(self):
        data = {
            "title": "Updated Title",
            "content": "Updated Content",
            "author": self.user.id
        }
        response = self.client.put(f'/api/blog_posts/{self.post.id}/', data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], "Updated Title")

    def test_delete_blog_post(self):
        response = self.client.delete(f'/api/blog_posts/{self.post.id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

class CommentAPITestCase(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(username='commenter', password='pass456')
        self.token = Token.objects.create(user=self.user)
        self.api_authentication()

        self.post = BlogPost.objects.create(
            title='Post for Comments',
            content='Commentable post.',
            author=self.user
        )

        self.comment = Comment.objects.create(
            post=self.post,
            author=self.user,
            content='Initial comment'
        )

    def api_authentication(self):
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.token.key)

    def test_create_comment(self):
        data = {
            "post": self.post.id,
            "content": "A new comment",
            "author": self.user.id
        }
        response = self.client.post('/api/comments/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Comment.objects.count(), 1)
        self.assertEqual(Comment.objects.first().content, 'This is a test comment.')
    def test_list_comments(self):
        response = self.client.get('/api/comments/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_update_comment(self):
        data = {
            "post": self.post.id,
            "content": "Edited comment",
            "author": self.user.id
        }
        response = self.client.put(f'/api/comments/{self.comment.id}/', data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["content"], "Edited comment")

    def test_delete_comment(self):
        response = self.client.delete(f'/api/comments/{self.comment.id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
