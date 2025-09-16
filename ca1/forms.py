from flask_wtf import FlaskForm, RecaptchaField
from wtforms import StringField, PasswordField, SubmitField, SelectField, IntegerField
from wtforms.validators import InputRequired, EqualTo, NumberRange
from wtforms.widgets import TextArea

class RegistrationForm(FlaskForm):
    email = StringField("Email Address:", validators=[InputRequired()])
    forename = StringField("First Name:", validators=[InputRequired()])
    surname = StringField("Last Name:", validators=[InputRequired()])
    password = PasswordField("Password:", validators=[InputRequired()])
    password2 = PasswordField("Repeat Password:", validators=[InputRequired(), EqualTo("password")])
    submit = SubmitField("Submit")
    recaptcha = RecaptchaField()

class LoginForm(FlaskForm):
    email = StringField("Email Address:", validators=[InputRequired()])
    password = PasswordField("Password:", validators=[InputRequired()])
    submit = SubmitField("Submit")        

class AdminLoginForm(FlaskForm):
    admin_id = IntegerField("Administrator Identification", validators=[InputRequired()])
    password = PasswordField("Administrator Password", validators=[InputRequired()])
    submit = SubmitField("Log in")

class ContactForm(FlaskForm):
    name = StringField("Please enter your name", validators=[InputRequired()])
    email = StringField("Please enter your email; we will use this to get back to you.", validators=[InputRequired()])
    message = StringField("Please enter your message", validators=[InputRequired()], widget=TextArea())
    submit = SubmitField("Submit")
    recaptcha = RecaptchaField()

class WeddingForm(FlaskForm):
    size = IntegerField(validators=[InputRequired(), NumberRange(37, 75)])
    metal = SelectField(choices=[
                ('yellow', 'Yellow Gold'),
                ('white', 'White Gold'),
                ('rose', 'Rose Gold')], validators=[InputRequired()])
    model = SelectField(choices=[ 
        (1, "Broad Plain Band - €800"), 
        (2, "Broad Celtic Band - €1000"),
        (3, "Broad Segmented Band - €900"),
        (4, "Narrow Plain Band - €700"),
        (5, "Narrow Band With Channel Set Diamonds - €1300"),
        (6, "Narrow Band With Pave Set Diamonds - €1500")])
    submit = SubmitField("Submit")

class DepositForm(FlaskForm):
    deposit = IntegerField("Deposit Amount")
    submit = SubmitField("Submit")

class ChangePasswordForm(FlaskForm):
    currentPass = PasswordField("Please enter your current password", validators=[InputRequired()])
    NewPassword = PasswordField("Please enter your new password", validators=[InputRequired()])
    newPass2 = PasswordField("Please confirm your new password", validators=[EqualTo("NewPassword"), InputRequired()])
    submit = SubmitField("Change your password")

class DeleteForm(FlaskForm):
    password = PasswordField("Please enter your password", validators=[InputRequired()])
    deletePhrase = StringField("Please type DELETE to confirm you wish to delete your account.", validators=[InputRequired()])
    submit = SubmitField("Delete your account? THIS ACTION CANNOT BE UNDONE")

class StockForm(FlaskForm):
    quantity = IntegerField("Enter new stock quantity", validators=[InputRequired(), NumberRange(0,100)])
    submit = SubmitField("Submit")