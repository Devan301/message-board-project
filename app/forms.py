from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Length, Email, EqualTo

class RegisterForm(FlaskForm):
    # Length limits enforced server-side — client limits alone are not sufficient
    username = StringField('Username', validators=[
        DataRequired(), Length(min=3, max=32)])
    email = StringField('Email', validators=[
        DataRequired(), Email(), Length(max=120)])
    password = PasswordField('Password', validators=[
        DataRequired(), Length(min=8, max=128)])
    confirm = PasswordField('Confirm password', validators=[
        DataRequired(), EqualTo('password')])
    submit = SubmitField('Register')

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[
        DataRequired(), Length(max=32)])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Log in')

class PostForm(FlaskForm):
    content = TextAreaField('Message', validators=[
        DataRequired(), Length(min=1, max=500)])
    submit = SubmitField('Post')

class CommentForm(FlaskForm):
    content = TextAreaField('Comment', validators=[
        DataRequired(), Length(min=1, max=300)])
    submit = SubmitField('Comment')
