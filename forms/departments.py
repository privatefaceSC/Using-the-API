from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField
from wtforms import BooleanField, SubmitField, EmailField
from wtforms.validators import DataRequired


class DepartmentsForm(FlaskForm):
    title = StringField('название отдела', validators=[DataRequired()])
    chief = StringField('Имя главного', validators=[DataRequired()])
    email_chief = EmailField('Почта', validators=[DataRequired()])
    members = TextAreaField('участники')
    submit = SubmitField('Применить')