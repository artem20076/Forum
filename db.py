"""
Модуль для работы с базой данных SQLite через SQLAlchemy ORM.
Содержит модели данных и функции CRUD для форума.
"""

from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
import bcrypt
import os
import sys

Base = declarative_base()

# Путь к базе данных
# Если запущено из exe, используем директорию exe файла
if getattr(sys, 'frozen', False):
    # Запущено из exe
    application_path = os.path.dirname(sys.executable)
else:
    # Запущено из скрипта
    application_path = os.path.dirname(os.path.abspath(__file__))

DB_PATH = os.path.join(application_path, 'forum.db')


# Модели данных
class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)
    full_name = Column(String, nullable=False)
    role = Column(String, nullable=False)  # 'USER', 'ADMIN'
    
    # Связи
    authored_topics = relationship('Topic', foreign_keys='Topic.author_id', back_populates='author')
    posts = relationship('Post', back_populates='author')


class Category(Base):
    __tablename__ = 'categories'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False)
    description = Column(Text)
    
    topics = relationship('Topic', back_populates='category')


class Topic(Base):
    __tablename__ = 'topics'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String, nullable=False)
    content = Column(Text)  # Первое сообщение темы
    author_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    category_id = Column(Integer, ForeignKey('categories.id'), nullable=False)
    is_locked = Column(String, default='NO')  # 'YES' или 'NO'
    is_pinned = Column(String, default='NO')  # 'YES' или 'NO'
    views_count = Column(Integer, default=0)
    posts_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    # Связи
    author = relationship('User', foreign_keys=[author_id], back_populates='authored_topics')
    category = relationship('Category', back_populates='topics')
    posts = relationship('Post', back_populates='topic', cascade='all, delete-orphan')


class Post(Base):
    __tablename__ = 'posts'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    topic_id = Column(Integer, ForeignKey('topics.id'), nullable=False)
    author_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    # Связи
    topic = relationship('Topic', back_populates='posts')
    author = relationship('User', back_populates='posts')


# Функции для работы с БД
def get_engine():
    """Создает и возвращает engine для подключения к БД."""
    return create_engine(f'sqlite:///{DB_PATH}', echo=False)


def get_session():
    """Создает и возвращает сессию БД."""
    engine = get_engine()
    Session = sessionmaker(bind=engine)
    return Session()


def init_db():
    """Инициализирует БД: создает все таблицы, если их нет."""
    engine = get_engine()
    Base.metadata.create_all(engine)
    
    # Создаем начальные данные, если БД пустая
    session = get_session()
    try:
        # Проверяем, есть ли пользователи
        if session.query(User).count() == 0:
            # Создаем администратора по умолчанию
            admin_password = bcrypt.hashpw('admin'.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            admin = User(
                username='admin',
                password_hash=admin_password,
                full_name='Администратор',
                role='ADMIN'
            )
            session.add(admin)
            
            # Создаем обычного пользователя
            user_password = bcrypt.hashpw('user'.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            user = User(
                username='user',
                password_hash=user_password,
                full_name='Пользователь',
                role='USER'
            )
            session.add(user)
            
            # Создаем категории форума по умолчанию
            categories = [
                Category(name='Общие обсуждения', description='Общие темы и разговоры'),
                Category(name='Вопросы и ответы', description='Задавайте вопросы и получайте ответы'),
                Category(name='Техническая поддержка', description='Помощь с техническими вопросами'),
                Category(name='Предложения', description='Предложения по улучшению'),
                Category(name='Оффтоп', description='Свободное общение')
            ]
            session.add_all(categories)
            
            session.commit()
    except Exception as e:
        session.rollback()
        raise e
    finally:
        session.close()


# Функции CRUD для пользователей
def create_user(username, password, full_name, role='USER'):
    """Создает нового пользователя."""
    session = get_session()
    try:
        password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        user = User(
            username=username,
            password_hash=password_hash,
            full_name=full_name,
            role=role
        )
        session.add(user)
        session.commit()
        return user
    except Exception as e:
        session.rollback()
        raise e
    finally:
        session.close()


def auth_user(username, password):
    """Аутентификация пользователя. Возвращает объект User или None."""
    session = get_session()
    try:
        user = session.query(User).filter(User.username == username).first()
        if user and bcrypt.checkpw(password.encode('utf-8'), user.password_hash.encode('utf-8')):
            return user
        return None
    finally:
        session.close()


def get_user_by_id(user_id):
    """Получает пользователя по ID."""
    session = get_session()
    try:
        return session.query(User).filter(User.id == user_id).first()
    finally:
        session.close()


def get_user_by_username(username):
    """Получает пользователя по логину."""
    session = get_session()
    try:
        return session.query(User).filter(User.username == username).first()
    finally:
        session.close()


def get_all_users():
    """Получает всех пользователей."""
    session = get_session()
    try:
        return session.query(User).all()
    finally:
        session.close()


def get_users_by_role(role):
    """Получает пользователей по роли."""
    session = get_session()
    try:
        return session.query(User).filter(User.role == role).all()
    finally:
        session.close()


# Функции CRUD для категорий
def get_all_categories():
    """Получает все категории."""
    session = get_session()
    try:
        return session.query(Category).all()
    finally:
        session.close()


def get_category_by_id(category_id):
    """Получает категорию по ID."""
    session = get_session()
    try:
        return session.query(Category).filter(Category.id == category_id).first()
    finally:
        session.close()


# Функции CRUD для тем форума
def create_topic(title, content, author_id, category_id):
    """Создает новую тему форума."""
    session = get_session()
    try:
        topic = Topic(
            title=title,
            content=content,
            author_id=author_id,
            category_id=category_id
        )
        session.add(topic)
        session.commit()
        
        # Создаем первый пост (сообщение автора темы)
        if content:
            post = Post(
                topic_id=topic.id,
                author_id=author_id,
                content=content
            )
            session.add(post)
            topic.posts_count = 1
            session.commit()
        
        return topic
    except Exception as e:
        session.rollback()
        raise e
    finally:
        session.close()


def get_topics(category_id=None, author_id=None, is_pinned=None):
    """Получает темы форума с фильтрацией."""
    session = get_session()
    try:
        query = session.query(Topic)
        
        if category_id:
            query = query.filter(Topic.category_id == category_id)
        if author_id:
            query = query.filter(Topic.author_id == author_id)
        if is_pinned:
            query = query.filter(Topic.is_pinned == is_pinned)
        
        # Сначала закрепленные, потом по дате обновления
        return query.order_by(Topic.is_pinned.desc(), Topic.updated_at.desc()).all()
    finally:
        session.close()


def get_topic_by_id(topic_id):
    """Получает тему по ID."""
    session = get_session()
    try:
        topic = session.query(Topic).filter(Topic.id == topic_id).first()
        if topic:
            # Увеличиваем счетчик просмотров
            topic.views_count += 1
            session.commit()
        return topic
    except Exception as e:
        session.rollback()
        return None
    finally:
        session.close()


def update_topic(topic_id, title=None, is_locked=None, is_pinned=None):
    """Обновляет тему."""
    session = get_session()
    try:
        topic = session.query(Topic).filter(Topic.id == topic_id).first()
        if topic:
            if title is not None:
                topic.title = title
            if is_locked is not None:
                topic.is_locked = is_locked
            if is_pinned is not None:
                topic.is_pinned = is_pinned
            topic.updated_at = datetime.now()
            session.commit()
            return topic
        return None
    except Exception as e:
        session.rollback()
        raise e
    finally:
        session.close()


# Функции CRUD для постов
def add_post(topic_id, author_id, content):
    """Добавляет пост в тему."""
    session = get_session()
    try:
        post = Post(
            topic_id=topic_id,
            author_id=author_id,
            content=content
        )
        session.add(post)
        
        # Обновляем счетчик постов в теме
        topic = session.query(Topic).filter(Topic.id == topic_id).first()
        if topic:
            topic.posts_count = session.query(Post).filter(Post.topic_id == topic_id).count() + 1
            topic.updated_at = datetime.now()
        
        session.commit()
        return post
    except Exception as e:
        session.rollback()
        raise e
    finally:
        session.close()


def get_posts_by_topic(topic_id):
    """Получает все посты темы."""
    session = get_session()
    try:
        return session.query(Post).filter(Post.topic_id == topic_id).order_by(Post.created_at).all()
    finally:
        session.close()


def update_post(post_id, content):
    """Обновляет пост."""
    session = get_session()
    try:
        post = session.query(Post).filter(Post.id == post_id).first()
        if post:
            post.content = content
            post.updated_at = datetime.now()
            session.commit()
            return post
        return None
    except Exception as e:
        session.rollback()
        raise e
    finally:
        session.close()

