from flask import Flask, render_template, request, redirect, url_for, flash
from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, BooleanField, IntegerField, TextAreaField
from wtforms.validators import DataRequired, Optional
import json
import os
from config import NEWS_SOURCES, KEYWORDS, FILTER_OPTIONS, EMAIL_CONFIG

app = Flask(__name__)
app.config['SECRET_KEY'] = os.urandom(24)

class SourceForm(FlaskForm):
    name = StringField('Source Name', validators=[DataRequired()])
    url = StringField('RSS URL', validators=[DataRequired()])
    category = SelectField('Category', choices=[
        ('tech', 'Technology'),
        ('business', 'Business'),
        ('science', 'Science'),
        ('health', 'Health'),
        ('sports', 'Sports')
    ])

class KeywordForm(FlaskForm):
    keyword = StringField('Keyword', validators=[DataRequired()])
    category = SelectField('Category', choices=[
        ('tech', 'Technology'),
        ('business', 'Business'),
        ('science', 'Science'),
        ('health', 'Health'),
        ('sports', 'Sports')
    ])

class FilterForm(FlaskForm):
    date_range = SelectField('Date Range', choices=[
        ('24h', 'Last 24 Hours'),
        ('7d', 'Last 7 Days'),
        ('30d', 'Last 30 Days'),
        ('custom', 'Custom Range')
    ])
    min_word_count = IntegerField('Minimum Word Count', validators=[Optional()])
    exclude_keywords = TextAreaField('Exclude Keywords (one per line)', validators=[Optional()])
    language = StringField('Language Code', validators=[Optional()])

@app.route('/')
def index():
    return render_template('index.html',
                         sources=NEWS_SOURCES,
                         keywords=KEYWORDS,
                         filter_options=FILTER_OPTIONS,
                         email_config=EMAIL_CONFIG)

@app.route('/add_source', methods=['GET', 'POST'])
def add_source():
    form = SourceForm()
    if form.validate_on_submit():
        category = form.category.data
        source = {
            'name': form.name.data,
            'url': form.url.data,
            'type': 'rss'
        }
        NEWS_SOURCES[category].append(source)
        flash('Source added successfully!')
        return redirect(url_for('index'))
    return render_template('add_source.html', form=form)

@app.route('/add_keyword', methods=['GET', 'POST'])
def add_keyword():
    form = KeywordForm()
    if form.validate_on_submit():
        category = form.category.data
        KEYWORDS[category].append(form.keyword.data)
        flash('Keyword added successfully!')
        return redirect(url_for('index'))
    return render_template('add_keyword.html', form=form)

@app.route('/configure_filters', methods=['GET', 'POST'])
def configure_filters():
    form = FilterForm()
    if form.validate_on_submit():
        FILTER_OPTIONS['date_range']['default'] = form.date_range.data
        FILTER_OPTIONS['min_word_count']['value'] = form.min_word_count.data
        FILTER_OPTIONS['exclude_keywords']['keywords'] = [
            k.strip() for k in form.exclude_keywords.data.split('\n') if k.strip()
        ]
        FILTER_OPTIONS['language']['default'] = form.language.data
        flash('Filters updated successfully!')
        return redirect(url_for('index'))
    return render_template('configure_filters.html', form=form)

@app.route('/test_digest')
def test_digest():
    from news_digest import generate_and_send_digest
    generate_and_send_digest()
    flash('Test digest sent!')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True) 