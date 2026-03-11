from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SelectField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError
from models.user import User


class RegistrationForm(FlaskForm):
    """User registration form"""
    
    name = StringField('Full Name', 
                      validators=[DataRequired(), Length(min=2, max=100)])
    
    email = StringField('Email Address', 
                       validators=[DataRequired(), Email(), Length(max=120)])
    
    password = PasswordField('Password', 
                            validators=[DataRequired(), Length(min=6, max=50)])
    
    confirm_password = PasswordField('Confirm Password', 
                                    validators=[DataRequired(), EqualTo('password', message='Passwords must match')])
    
    role = SelectField('Register As', 
                      choices=[('user', 'Employee'), ('provider', 'Canteen Provider'), ('vendor', 'Food Vendor'), ('admin', 'Administrator')],
                      validators=[DataRequired()])
    
    company_name = SelectField('Company', 
                              choices=[
                                  ('', 'Select Company'),
                                  ('Infosys', 'Infosys'),
                                  ('TCS', 'TCS'),
                                  ('Wipro', 'Wipro'),
                                  ('Accenture', 'Accenture'),
                                  ('IBM', 'IBM'),
                                  ('Microsoft', 'Microsoft'),
                                  ('Google', 'Google'),
                                  ('Amazon', 'Amazon')
                              ],
                              validators=[])
    
    state = SelectField('State', 
                       choices=[
                           ('', 'Select State'),
                           ('Andhra Pradesh', 'Andhra Pradesh'),
                           ('Arunachal Pradesh', 'Arunachal Pradesh'),
                           ('Assam', 'Assam'),
                           ('Bihar', 'Bihar'),
                           ('Chhattisgarh', 'Chhattisgarh'),
                           ('Goa', 'Goa'),
                           ('Gujarat', 'Gujarat'),
                           ('Haryana', 'Haryana'),
                           ('Himachal Pradesh', 'Himachal Pradesh'),
                           ('Jharkhand', 'Jharkhand'),
                           ('Karnataka', 'Karnataka'),
                           ('Kerala', 'Kerala'),
                           ('Madhya Pradesh', 'Madhya Pradesh'),
                           ('Maharashtra', 'Maharashtra'),
                           ('Manipur', 'Manipur'),
                           ('Meghalaya', 'Meghalaya'),
                           ('Mizoram', 'Mizoram'),
                           ('Nagaland', 'Nagaland'),
                           ('Odisha', 'Odisha'),
                           ('Punjab', 'Punjab'),
                           ('Rajasthan', 'Rajasthan'),
                           ('Sikkim', 'Sikkim'),
                           ('Tamil Nadu', 'Tamil Nadu'),
                           ('Telangana', 'Telangana'),
                           ('Tripura', 'Tripura'),
                           ('Uttar Pradesh', 'Uttar Pradesh'),
                           ('Uttarakhand', 'Uttarakhand'),
                           ('West Bengal', 'West Bengal'),
                           ('Delhi', 'Delhi'),
                           ('Jammu and Kashmir', 'Jammu and Kashmir'),
                           ('Ladakh', 'Ladakh'),
                           ('Puducherry', 'Puducherry')
                       ],
                       validators=[],
                       validate_choice=False)
    
    city = SelectField('City', 
                      choices=[('', 'Select City')],
                      validators=[],
                      validate_choice=False)
    
    address = TextAreaField('Address', 
                           validators=[Length(max=500)])
    
    submit = SubmitField('Register')
    
    def validate_email(self, email):
        """Check if email already exists"""
        user = User.query.filter_by(email=email.data.lower().strip()).first()
        if user:
            raise ValidationError('Email address already registered. Please use a different one.')
    
    def validate_company_name(self, company_name):
        """Check if company is selected for non-vendor roles"""
        if self.role.data != 'vendor' and not company_name.data:
            raise ValidationError('Please select a company.')
    
    def validate_state(self, state):
        """Check if state is selected"""
        if not state.data:
            raise ValidationError('Please select a state.')
        # Skip validation for vendor role as they can serve multiple states
        if self.role.data == 'vendor':
            return
    
    def validate_city(self, city):
        """Check if city is selected"""
        if not city.data:
            raise ValidationError('Please select a city.')
        # Skip validation for vendor role as they can serve multiple cities
        if self.role.data == 'vendor':
            return
    



class LoginForm(FlaskForm):
    """User login form"""
    
    email = StringField('Email Address', 
                       validators=[DataRequired(), Email()])
    
    password = PasswordField('Password', 
                            validators=[DataRequired()])
    
    submit = SubmitField('Login')