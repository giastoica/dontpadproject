from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from apps.links.models import Link
import random

class Command(BaseCommand):
    help = 'Generates dummy links for testing'

    def handle(self, *args, **kwargs):
        user = User.objects.first()
        if not user:
            self.stdout.write('No user found, creating admin...')
            user = User.objects.create_superuser('admin', 'admin@example.com', 'admin')
            self.stdout.write('Created superuser: admin/admin')
        
        self.stdout.write(f'Generating links for user: {user.username}')
        
        link_data = [
            ("The Django Web Framework", "https://djangoproject.com", "Django represents a high-level Python web framework that encourages rapid development and clean, pragmatic design. It basically takes care of much of the hassle of Web development, so you can focus on writing your app without needing to reinvent the wheel."),
            ("Python 3.12 Release Notes", "https://docs.python.org/3/whatsnew/3.12.html", "Summary of new features in Python 3.12: specialized adaptive interpreter, improved error messages, and performance improvements for f-strings. A must-read for upgrading our backend services."),
            ("GitHub Copilot Features", "https://github.com/features/copilot", "GitHub Copilot turns natural language prompts into coding suggestions across dozens of languages. It helps write code faster and with less work. Notes: Used this for the login component refactor."),
            ("React - A JavaScript library for building user interfaces", "https://react.dev", "React lets you build user interfaces out of individual pieces called components. Create your own React components like Thumbnail, LikeButton, and Video. Then combine them into entire screens, pages, and apps."),
            ("Tailwind CSS - Rapidly build modern websites", "https://tailwindcss.com", "A utility-first CSS framework packed with classes like flex, pt-4, text-center and rotate-90 that can be composed to build any design, directly in your markup. Note: We are using this for the dashboard restyle."),
            ("Docker - Build, Share, and Run Any App, Anywhere", "https://www.docker.com", "Docker is an open platform for developing, shipping, and running applications. Docker enables you to separate your applications from your infrastructure so you can deliver software quickly."),
            ("PostgreSQL: The World's Most Advanced Open Source Relational Database", "https://www.postgresql.org", "PostgreSQL is a powerful, open source object-relational database system with over 35 years of active development that has earned it a strong reputation for reliability, feature robustness, and performance."),
            ("MDN Web Docs - HTML: HyperText Markup Language", "https://developer.mozilla.org/en-US/docs/Web/HTML", "HTML (HyperText Markup Language) is the most basic building block of the Web. It defines the meaning and structure of web content. Other technologies besides HTML are generally used to describe a web page's appearance/presentation (CSS) or functionality/behavior (JavaScript)."),
            ("Stack Overflow - How link generation works", "https://stackoverflow.com", "Saved this thread about best practices for generating random seed data in Python django. Suggests using Faker library but custom lists are fine for small sets."),
            ("Hacker News - Y Combinator", "https://news.ycombinator.com", "Top story today: 'The End of the Internet?'. Interesting discussion on decentralized protocols in the comments section. Need to read later."),
        ]
        
        # Add some randomness to make it look real
        # adjectives = ["Cool", "Useful", "My", "Best", "Top"] # Removing adjectives to keep titles clean as per 'name of the page' request
        
        created_count = 0
        for title, url, note in link_data:
            # Check if link already exists to avoid duplication if run multiple times
            if not Link.objects.filter(user=user, url=url).exists():
                Link.objects.create(
                    user=user,
                    title=title,
                    url=url,
                    notes=note
                )
                created_count += 1
            
        if created_count == 0:
            self.stdout.write(self.style.WARNING('No new links created (duplicates skipped).'))
        else:
            self.stdout.write(self.style.SUCCESS(f'Successfully created {created_count} links'))
