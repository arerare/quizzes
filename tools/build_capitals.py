#!/usr/bin/env python3
"""Generates the capital-city quizzes from the existing country/state quizzes.

Each item keeps its map region (the country or state), so Point & click asks for a
capital and you click the country. Edit CAPITALS to change names or aliases:
region id -> capital, or (capital, [aliases]).
"""
import json
from pathlib import Path

QUIZZES = Path(__file__).resolve().parent.parent / 'src/main/resources/quizzes'

CAPITALS = {
    'AFG': 'Kabul', 'ALB': 'Tirana', 'DZA': 'Algiers', 'AND': 'Andorra la Vella', 'AGO': 'Luanda',
    'ATG': ("Saint John's", ['St Johns']), 'ARG': 'Buenos Aires', 'ARM': 'Yerevan', 'AUS': 'Canberra',
    'AUT': 'Vienna', 'AZE': 'Baku', 'BHS': 'Nassau', 'BHR': 'Manama', 'BGD': 'Dhaka', 'BRB': 'Bridgetown',
    'BLR': 'Minsk', 'BEL': 'Brussels', 'BLZ': 'Belmopan', 'BEN': ('Porto-Novo', ['Cotonou']),
    'BTN': 'Thimphu', 'BOL': ('Sucre', ['La Paz']), 'BIH': 'Sarajevo', 'BWA': 'Gaborone', 'BRA': 'Brasilia',
    'BRN': 'Bandar Seri Begawan', 'BGR': 'Sofia', 'BFA': 'Ouagadougou', 'BDI': ('Gitega', ['Bujumbura']),
    'KHM': 'Phnom Penh', 'CMR': 'Yaounde', 'CAN': 'Ottawa', 'CPV': 'Praia', 'CAF': 'Bangui', 'TCD': "N'Djamena",
    'CHL': 'Santiago', 'CHN': ('Beijing', ['Peking']), 'COL': 'Bogota', 'COM': 'Moroni', 'CRI': 'San Jose',
    'HRV': 'Zagreb', 'CUB': 'Havana', 'CYP': 'Nicosia', 'CZE': 'Prague', 'COD': 'Kinshasa', 'DNK': 'Copenhagen',
    'DJI': 'Djibouti', 'DMA': 'Roseau', 'DOM': 'Santo Domingo', 'ECU': 'Quito', 'EGY': 'Cairo',
    'SLV': 'San Salvador', 'GNQ': ('Malabo', ['Ciudad de la Paz']), 'ERI': 'Asmara', 'EST': 'Tallinn',
    'SWZ': ('Mbabane', ['Lobamba']), 'ETH': 'Addis Ababa', 'FJI': 'Suva', 'FIN': 'Helsinki', 'FRA': 'Paris',
    'GAB': 'Libreville', 'GMB': 'Banjul', 'GEO': 'Tbilisi', 'DEU': 'Berlin', 'GHA': 'Accra', 'GRC': 'Athens',
    'GRD': "Saint George's", 'GTM': 'Guatemala City', 'GIN': 'Conakry', 'GNB': 'Bissau', 'GUY': 'Georgetown',
    'HTI': 'Port-au-Prince', 'HND': 'Tegucigalpa', 'HUN': 'Budapest', 'ISL': 'Reykjavik', 'IND': 'New Delhi',
    'IDN': 'Jakarta', 'IRN': 'Tehran', 'IRQ': 'Baghdad', 'IRL': 'Dublin', 'ISR': 'Jerusalem', 'ITA': 'Rome',
    'CIV': ('Yamoussoukro', ['Abidjan']), 'JAM': 'Kingston', 'JPN': 'Tokyo', 'JOR': 'Amman', 'KAZ': 'Astana',
    'KEN': 'Nairobi', 'KIR': ('Tarawa', ['South Tarawa']), 'KOS': ('Pristina', ['Prishtina']),
    'KWT': 'Kuwait City', 'KGZ': 'Bishkek', 'LAO': 'Vientiane', 'LVA': 'Riga', 'LBN': 'Beirut', 'LSO': 'Maseru',
    'LBR': 'Monrovia', 'LBY': 'Tripoli', 'LIE': 'Vaduz', 'LTU': 'Vilnius', 'LUX': 'Luxembourg City',
    'MDG': 'Antananarivo', 'MWI': 'Lilongwe', 'MYS': 'Kuala Lumpur', 'MDV': 'Male', 'MLI': 'Bamako',
    'MLT': 'Valletta', 'MHL': 'Majuro', 'MRT': 'Nouakchott', 'MUS': 'Port Louis', 'MEX': 'Mexico City',
    'FSM': 'Palikir', 'MDA': 'Chisinau', 'MCO': 'Monaco', 'MNG': 'Ulaanbaatar', 'MNE': 'Podgorica',
    'MAR': 'Rabat', 'MOZ': 'Maputo', 'MMR': ('Naypyidaw', ['Nay Pyi Taw']), 'NAM': 'Windhoek', 'NRU': 'Yaren',
    'NPL': 'Kathmandu', 'NLD': 'Amsterdam', 'NZL': 'Wellington', 'NIC': 'Managua', 'NER': 'Niamey',
    'NGA': 'Abuja', 'PRK': 'Pyongyang', 'MKD': 'Skopje', 'NOR': 'Oslo', 'OMN': 'Muscat', 'PAK': 'Islamabad',
    'PLW': ('Ngerulmud', ['Melekeok']), 'PSX': 'Ramallah', 'PAN': 'Panama City', 'PNG': 'Port Moresby',
    'PRY': 'Asuncion', 'PER': 'Lima', 'PHL': 'Manila', 'POL': 'Warsaw', 'PRT': 'Lisbon', 'QAT': 'Doha',
    'COG': 'Brazzaville', 'ROU': 'Bucharest', 'RUS': 'Moscow', 'RWA': 'Kigali', 'KNA': 'Basseterre',
    'LCA': 'Castries', 'VCT': 'Kingstown', 'WSM': 'Apia', 'SMR': 'San Marino', 'STP': 'Sao Tome',
    'SAU': 'Riyadh', 'SEN': 'Dakar', 'SRB': 'Belgrade', 'SYC': 'Victoria', 'SLE': 'Freetown',
    'SGP': 'Singapore', 'SVK': 'Bratislava', 'SVN': 'Ljubljana', 'SLB': 'Honiara', 'SOM': 'Mogadishu',
    'ZAF': ('Pretoria', ['Cape Town', 'Bloemfontein']), 'KOR': 'Seoul', 'SDS': 'Juba', 'ESP': 'Madrid',
    'LKA': ('Sri Jayawardenepura Kotte', ['Kotte', 'Colombo']), 'SDN': 'Khartoum', 'SUR': 'Paramaribo',
    'SWE': 'Stockholm', 'CHE': 'Bern', 'SYR': 'Damascus', 'TWN': 'Taipei', 'TJK': 'Dushanbe',
    'TZA': ('Dodoma', ['Dar es Salaam']), 'THA': 'Bangkok', 'TLS': 'Dili', 'TGO': 'Lome', 'TON': "Nuku'alofa",
    'TTO': 'Port of Spain', 'TUN': 'Tunis', 'TUR': 'Ankara', 'TKM': 'Ashgabat', 'TUV': 'Funafuti',
    'UGA': 'Kampala', 'UKR': ('Kyiv', ['Kiev']), 'ARE': 'Abu Dhabi', 'GBR': 'London',
    'USA': ('Washington, D.C.', ['Washington', 'Washington DC']), 'URY': 'Montevideo', 'UZB': 'Tashkent',
    'VUT': 'Port Vila', 'VAT': 'Vatican City', 'VEN': 'Caracas', 'VNM': 'Hanoi', 'YEM': ("Sana'a", ['Sanaa']),
    'ZMB': 'Lusaka', 'ZWE': 'Harare',
}

US_CAPITALS = {
    'AL': 'Montgomery', 'AK': 'Juneau', 'AZ': 'Phoenix', 'AR': 'Little Rock', 'CA': 'Sacramento',
    'CO': 'Denver', 'CT': 'Hartford', 'DE': 'Dover', 'FL': 'Tallahassee', 'GA': 'Atlanta', 'HI': 'Honolulu',
    'ID': 'Boise', 'IL': 'Springfield', 'IN': 'Indianapolis', 'IA': 'Des Moines', 'KS': 'Topeka',
    'KY': 'Frankfort', 'LA': 'Baton Rouge', 'ME': 'Augusta', 'MD': 'Annapolis', 'MA': 'Boston',
    'MI': 'Lansing', 'MN': 'Saint Paul', 'MS': 'Jackson', 'MO': 'Jefferson City', 'MT': 'Helena',
    'NE': 'Lincoln', 'NV': 'Carson City', 'NH': 'Concord', 'NJ': 'Trenton', 'NM': 'Santa Fe', 'NY': 'Albany',
    'NC': 'Raleigh', 'ND': 'Bismarck', 'OH': 'Columbus', 'OK': 'Oklahoma City', 'OR': 'Salem',
    'PA': 'Harrisburg', 'RI': 'Providence', 'SC': 'Columbia', 'SD': 'Pierre', 'TN': 'Nashville', 'TX': 'Austin',
    'UT': 'Salt Lake City', 'VT': 'Montpelier', 'VA': 'Richmond', 'WA': 'Olympia', 'WV': 'Charleston',
    'WI': 'Madison', 'WY': 'Cheyenne',
}
US_ALIASES = {'MN': ['St Paul']}

# (source file, output id, title, description)
CONTINENTS = [
    ('world-countries', 'world-capitals', 'Capitals of the World', 'world'),
    ('european-countries', 'european-capitals', 'Capitals of Europe', 'Europe'),
    ('asian-countries', 'asian-capitals', 'Capitals of Asia', 'Asia'),
    ('african-countries', 'african-capitals', 'Capitals of Africa', 'Africa'),
    ('north-american-countries', 'north-american-capitals', 'Capitals of North America', 'North America'),
    ('south-american-countries', 'south-american-capitals', 'Capitals of South America', 'South America'),
    ('oceanian-countries', 'oceanian-capitals', 'Capitals of Oceania', 'Oceania'),
]


def capital(region, table):
    value = table[region]
    return value if isinstance(value, tuple) else (value, [])


def build(source, out_id, title, description, table, aliases=None):
    """variantOf hides the quiz from the list; it is offered as a Capitals toggle on the source quiz."""
    quiz = json.loads((QUIZZES / f'{source}.json').read_text())
    items = []
    for item in quiz['items']:
        name, extra = capital(item['region'], table)
        extra = extra + (aliases or {}).get(item['region'], [])
        new = {'label': item['label'], 'answer': name}
        if extra:
            new['aliases'] = extra
        new['region'] = item['region']
        if item.get('groups'):
            new['groups'] = item['groups']
        items.append(new)
    result = {
        'id': out_id,
        'title': title,
        'description': description,
        'category': quiz['category'],
        'defaultSeconds': quiz['defaultSeconds'],
        'map': quiz['map'],
        'variantOf': source,
        'items': items,
    }
    (QUIZZES / f'{out_id}.json').write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n')
    print(out_id, len(items))


for source, out_id, title, where in CONTINENTS:
    place = 'the world' if where == 'world' else where
    build(source, out_id, title,
          f'Name the capital of every country in {place} – each correct answer lights up its country on the map.',
          CAPITALS)
build('us-states', 'us-capitals', 'US state capitals',
      'Name the capital of all 50 states – each correct answer lights up its state on the map.',
      US_CAPITALS, US_ALIASES)
