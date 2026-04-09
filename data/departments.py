import datetime
import sqlalchemy #Это библиотека SQLAlchemy — она нужна, чтобы работать с базой данных через Python (ORM).
from sqlalchemy import orm#Импортируем часть SQLAlchemy для работы со связями между таблицами.
from .db_session import SqlAlchemyBase#это "основа" для всех моделей базы данных.
from sqlalchemy import JSON



class Department(SqlAlchemyBase):
    __tablename__ = 'department'

    id = sqlalchemy.Column(sqlalchemy.Integer,
                           primary_key=True, autoincrement=True)
    title = sqlalchemy.Column(sqlalchemy.String, nullable=True)
    chief = sqlalchemy.Column(sqlalchemy.Integer, nullable=True)
    email = sqlalchemy.Column(sqlalchemy.String,
                              index=True, nullable=True)
    members = sqlalchemy.Column(sqlalchemy.String, nullable=True)
    user_id = sqlalchemy.Column(sqlalchemy.Integer,
                                sqlalchemy.ForeignKey("users.id"))
    user = orm.relationship('User', back_populates='departments')

    def __repr__(self):
        return f'{self.id}  {self.title}  {self.chief}  {self.members}'


