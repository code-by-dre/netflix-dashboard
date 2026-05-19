# import dash, pandas and plotly packages under interpreter settings
from dash import Dash, dcc, html, Input, Output, callback
import pandas as pd
import plotly.express as px

# loading data and the encoding allows us to read special characters
df = pd.read_csv("netflix_titles.csv", encoding='latin1')

# converting the data to read and cleaning the data
df['date_added'] = pd.to_datetime(df['date_added'].str.strip(), errors='coerce')
df['year_added'] = df['date_added'].dt.year.fillna(0).astype(int)
df['release_year'] = df['release_year'].fillna(0).astype(int)

# getting the duration of the movies and series
df['duration'] = df['duration'].fillna('0')
df['duration_min'] = df[df['type'] == 'Movie']['duration'].str.extract('(\d+)').astype(float)
df['duration_seasons'] = df[df['type'] == 'TV Show']['duration'].str.extract('(\d+)').astype(float)

# creating a combined duration column of both movies and series
df['duration_value'] = df.apply(lambda x: x['duration_min'] if x['type'] == 'Movie' else x['duration_seasons'], axis=1)

# getting the genre and country
df['country'] = df['country'].fillna('Unknown').apply(lambda x: x.split(',')[0].strip())
df['listed_in'] = df['listed_in'].fillna('Uncategorized')

# initialising the app
app = Dash(__name__, title='Netflix Content Dashboard')  # title appears on tab in browser
server = app.server  # for the deployment

# getting the years for the year dropdown
available_years = sorted(df['release_year'].unique())
year_options = [{'label': str(year), 'value': year} for year in available_years]

# layout with a sidebar
app.layout = html.Div([
    # storage component for the data
    dcc.Store(id='filtered-data-store'),

    # the sidebar and main content wrapped
    html.Div([
        # the sidebar
        html.Div([
            # heading filter with logo on side
            html.Div([
                html.H2("Filters", style={
                    'color': 'white',
                    'margin': '0',
                    'fontFamily': 'Arial'
                }),
                html.Img(  # netflix logo added
                    src='https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTK-b-GRJP49S_nvl8UDCQ2DDusVBUmQcN1Ug&s',
                    style={
                        'height': '60px',
                        'marginLeft': '10px'
                    })
            ], style={
                'display': 'flex',
                'alignItems': 'center',
                'justifyContent': 'space-between',
                'padding': '10px'
            }),

            html.Label("Select Year:", style={'color': 'white', 'marginTop': '20px'}),
            dcc.Dropdown(
                id='year-dropdown',
                options=[{'label': 'All Years', 'value': 'All'}] + year_options,
                value='All',
                clearable=False,
                style={'color': 'black', 'marginBottom': '20px'}
            ),

            html.Label("Select Content Type:", style={'color': 'white', 'marginTop': '20px'}),
            dcc.Dropdown(
                id='type-dropdown',
                options=[
                    {'label': 'All', 'value': 'All'},
                    {'label': 'Movie', 'value': 'Movie'},
                    {'label': 'TV Show', 'value': 'TV Show'}
                ],
                value='All',
                clearable=False,
                style={'color': 'black', 'marginBottom': '20px'}
            ),

            html.Label("Select Genre:", style={'color': 'white'}),
            dcc.Dropdown(
                id='genre-dropdown',
                options=[{'label': 'All', 'value': 'All'}] +
                        [{'label': genre, 'value': genre}
                         for genre in sorted(df['listed_in'].str.split(', ').explode().unique())],
                value='All',
                multi=False,
                style={'color': 'black'}
            )
        ], style={
            'width': '20%',
            'padding': '20px',
            'backgroundColor': '#101010',
            'height': '100vh',
            'position': 'fixed'
        }),

        # the main content area where the graphs will be
        html.Div([  # main heading
            html.H1("A Netflix Dashboard", style={'textAlign': 'center', 'color': '#E50914', 'fontFamily': 'Arial'}),
            html.Hr(),

            html.Div([  # divs and styling for graphs
                html.Div([
                    dcc.Graph(id='genre-distribution')
                ], style={'width': '48%', 'display': 'inline-block', 'padding': '10px'}),

                html.Div([
                    dcc.Graph(id='type-analysis')
                ], style={'width': '48%', 'display': 'inline-block', 'padding': '10px'}),
            ]),

            html.Div([
                dcc.Graph(id='release-timeline')
            ], style={'padding': '10px'}),

            html.Div([
                html.Div([
                    dcc.Graph(id='duration-patterns')
                ], style={'width': '48%', 'display': 'inline-block', 'padding': '10px'}),

                html.Div([
                    dcc.Graph(id='geo-spread')
                ], style={'width': '48%', 'display': 'inline-block', 'padding': '10px'}),
            ])
        ], style={
            'marginLeft': '22%',
            'padding': '20px',
            'width': '78%'
        })
    ])
])


# filtering data and storing the results dynamically
@app.callback(
    Output('filtered-data-store', 'data'),
    [Input('year-dropdown', 'value'),
     Input('type-dropdown', 'value'),
     Input('genre-dropdown', 'value')]
)
def filter_data(year, content_type, genre):
    filtered_df = df.copy()

    if year != 'All':
        filtered_df = filtered_df[filtered_df['release_year'] == year]

    if content_type != 'All':
        filtered_df = filtered_df[filtered_df['type'] == content_type]

    if genre != 'All':
        filtered_df = filtered_df[filtered_df['listed_in'].str.contains(genre, na=False)]

    # ensuring all the required columns exist and handling it correctly if empty
    for col in ['duration_min', 'duration_seasons', 'duration_value', 'country', 'listed_in', 'release_year', 'type',
                'title']:
        if col not in filtered_df.columns:
            filtered_df[col] = None

    return filtered_df.to_dict('records')


# the 5 different graphs and styling for them,
# I used an appropriate netflix colour scheme for my graphs
@app.callback(
    Output('genre-distribution', 'figure'),
    Input('filtered-data-store', 'data')
)
def update_genre_distribution(data):
    filtered_df = pd.DataFrame(data)
    genre_counts = filtered_df['listed_in'].str.split(', ').explode().value_counts().head(10)
    fig = px.bar(
        genre_counts,
        x=genre_counts.index,
        y=genre_counts.values,
        title="The Top 10 Genres",
        labels={'x': 'Genre  Categories', 'y': 'Count'},
        color=genre_counts.index,
        color_discrete_sequence=['#E50914', '#8D9D9A', '#940404', '#A66968', '#3A4749']
    )
    fig.update_layout(bargap=0.2, xaxis_title='Genre Categories', plot_bgcolor='white', xaxis_tickangle=-40, width=600, height=500, showlegend=False)
    return fig


@app.callback(
    Output('type-analysis', 'figure'),
    Input('filtered-data-store', 'data')
)
def update_type_analysis(data):
    filtered_df = pd.DataFrame(data)
    type_counts = filtered_df['type'].value_counts()
    fig = px.pie(
        type_counts,
        names=type_counts.index,
        values=type_counts.values,
        title="Movies vs TV Shows",
        hole=0.4,
        color=type_counts.index,
        color_discrete_map={'Movie': '#E50914', 'TV Show': '#3A4749'},
        height=500
    )
    return fig


@app.callback(
    Output('release-timeline', 'figure'),
    Input('filtered-data-store', 'data')
)
def update_release_timeline(data):
    filtered_df = pd.DataFrame(data)

    if filtered_df.empty or 'year_added' not in filtered_df.columns or 'type' not in filtered_df.columns:
        return px.line(title="No data available for selected filters")

    timeline = filtered_df[filtered_df['year_added'] > 0].groupby(['year_added', 'type']).size().reset_index(
        name='count')

    if timeline.empty:
        return px.line(title="No data available for selected filters")

    fig = px.line(
        timeline,
        x='year_added',
        y='count',
        color='type',
        title="The Content Added Over Time",
        labels={'year_added': 'The Year it was Added to Netflix', 'count': 'The Number of Titles'},
        markers=True,
        color_discrete_map={'Movie': '#E50914', 'TV Show': '#3A4749'}
    )

    fig.update_traces(line_width=3, marker=dict(size=8))
    fig.update_layout(
        plot_bgcolor='white',
        xaxis=dict(title='The Year Added', range=[2000, 2025]),
        yaxis=dict(title='The Number of Titles Added'),
        legend_title_text='Content Type'
    )
    return fig


@app.callback(
    Output('duration-patterns', 'figure'),
    Input('filtered-data-store', 'data')
)
def update_duration_patterns(data):
    filtered_df = pd.DataFrame(data)

    # Create custom hover text
    filtered_df['hover_text'] = filtered_df.apply(
        lambda x: f"{x['title']}<br>{x['duration_min']} min" if x['type'] == 'Movie'
        else f"{x['title']}<br>{x['duration_seasons']} seasons",
        axis=1
    )

    fig = px.scatter(
        filtered_df,
        x='release_year',
        y='duration_value',
        color='type',
        title="Content Length Trends",
        hover_name='hover_text',
        color_discrete_map={'Movie': '#E50914', 'TV Show': '#3A4749'},
        template='plotly_white',
        labels={
            'release_year': 'Release Year',
            'duration_value': 'Duration',
            'type': 'Content Type'
        }
    )

    # customizes the y-axis label
    y_title = "Duration (Minutes/Seasons)" if len(filtered_df['type'].unique()) == 2 else \
        "Duration (Minutes)" if 'Movie' in filtered_df['type'].unique() else \
        "Duration (Seasons)"

    fig.update_layout(
        plot_bgcolor='white',
        xaxis_title='The Release Year',
        yaxis_title=y_title,
        hovermode='closest',
        legend_title_text='Content Type'
    )
    return fig


@app.callback(
    Output('geo-spread', 'figure'),
    Input('filtered-data-store', 'data')
)
def update_geo_spread(data):
    filtered_df = pd.DataFrame(data)
    country_counts = filtered_df['country'].value_counts().reset_index()
    country_counts.columns = ['country', 'count']

    fig = px.choropleth(
        country_counts,
        locations='country',
        locationmode='country names',
        color='count',
        title="Content Production by Country",
        color_continuous_scale=['#E50914', '#8D9D9A', '#940404', '#A66968', '#3A4749'],
        hover_name='country'
    )
    fig.update_geos(showcountries=True, countrycolor="lightgray")
    return fig


# runs the program
if __name__ == '__main__':
    app.run_server(debug=True, dev_tools_hot_reload=True)

