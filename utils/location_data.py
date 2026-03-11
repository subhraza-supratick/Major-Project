"""
Indian States and Cities mapping for location selection
"""

INDIAN_STATES_CITIES = {
    'Andhra Pradesh': [
        'Visakhapatnam', 'Vijayawada', 'Guntur', 'Nellore', 'Kurnool', 
        'Rajahmundry', 'Tirupati', 'Kadapa', 'Anantapur', 'Vizianagaram'
    ],
    'Arunachal Pradesh': [
        'Itanagar', 'Naharlagun', 'Pasighat', 'Tezpur', 'Bomdila'
    ],
    'Assam': [
        'Guwahati', 'Silchar', 'Dibrugarh', 'Jorhat', 'Nagaon', 
        'Tinsukia', 'Tezpur', 'Bongaigaon', 'Dhubri', 'Karimganj'
    ],
    'Bihar': [
        'Patna', 'Gaya', 'Bhagalpur', 'Muzaffarpur', 'Purnia', 
        'Darbhanga', 'Bihar Sharif', 'Arrah', 'Begusarai', 'Katihar'
    ],
    'Chhattisgarh': [
        'Raipur', 'Bhilai', 'Korba', 'Bilaspur', 'Durg', 
        'Rajnandgaon', 'Jagdalpur', 'Raigarh', 'Ambikapur', 'Mahasamund'
    ],
    'Goa': [
        'Panaji', 'Margao', 'Vasco da Gama', 'Mapusa', 'Ponda'
    ],
    'Gujarat': [
        'Ahmedabad', 'Surat', 'Vadodara', 'Rajkot', 'Bhavnagar', 
        'Jamnagar', 'Junagadh', 'Gandhinagar', 'Anand', 'Navsari'
    ],
    'Haryana': [
        'Gurgaon', 'Faridabad', 'Panipat', 'Ambala', 'Yamunanagar', 
        'Rohtak', 'Hisar', 'Karnal', 'Sonipat', 'Panchkula'
    ],
    'Himachal Pradesh': [
        'Shimla', 'Dharamshala', 'Solan', 'Mandi', 'Palampur', 
        'Baddi', 'Nahan', 'Paonta Sahib', 'Sundernagar', 'Chamba'
    ],
    'Jharkhand': [
        'Ranchi', 'Jamshedpur', 'Dhanbad', 'Bokaro', 'Deoghar', 
        'Phusro', 'Hazaribagh', 'Giridih', 'Ramgarh', 'Medininagar'
    ],
    'Karnataka': [
        'Bangalore', 'Mysore', 'Hubli', 'Mangalore', 'Belgaum', 
        'Gulbarga', 'Davanagere', 'Bellary', 'Bijapur', 'Shimoga'
    ],
    'Kerala': [
        'Kochi', 'Thiruvananthapuram', 'Kozhikode', 'Thrissur', 'Kollam', 
        'Palakkad', 'Alappuzha', 'Malappuram', 'Kannur', 'Kasaragod'
    ],
    'Madhya Pradesh': [
        'Bhopal', 'Indore', 'Gwalior', 'Jabalpur', 'Ujjain', 
        'Sagar', 'Dewas', 'Satna', 'Ratlam', 'Rewa'
    ],
    'Maharashtra': [
        'Mumbai', 'Pune', 'Nagpur', 'Thane', 'Nashik', 
        'Aurangabad', 'Solapur', 'Amravati', 'Kolhapur', 'Sangli'
    ],
    'Manipur': [
        'Imphal', 'Thoubal', 'Bishnupur', 'Churachandpur', 'Ukhrul'
    ],
    'Meghalaya': [
        'Shillong', 'Tura', 'Jowai', 'Nongpoh', 'Baghmara'
    ],
    'Mizoram': [
        'Aizawl', 'Lunglei', 'Saiha', 'Champhai', 'Kolasib'
    ],
    'Nagaland': [
        'Kohima', 'Dimapur', 'Mokokchung', 'Tuensang', 'Wokha'
    ],
    'Odisha': [
        'Bhubaneswar', 'Cuttack', 'Rourkela', 'Brahmapur', 'Sambalpur', 
        'Puri', 'Balasore', 'Bhadrak', 'Baripada', 'Jharsuguda'
    ],
    'Punjab': [
        'Chandigarh', 'Ludhiana', 'Amritsar', 'Jalandhar', 'Patiala', 
        'Bathinda', 'Mohali', 'Firozpur', 'Batala', 'Pathankot'
    ],
    'Rajasthan': [
        'Jaipur', 'Jodhpur', 'Kota', 'Bikaner', 'Ajmer', 
        'Udaipur', 'Bhilwara', 'Alwar', 'Bharatpur', 'Sikar'
    ],
    'Sikkim': [
        'Gangtok', 'Namchi', 'Geyzing', 'Mangan', 'Jorethang'
    ],
    'Tamil Nadu': [
        'Chennai', 'Coimbatore', 'Madurai', 'Tiruchirappalli', 'Salem', 
        'Tirunelveli', 'Tiruppur', 'Vellore', 'Erode', 'Thoothukkudi'
    ],
    'Telangana': [
        'Hyderabad', 'Warangal', 'Nizamabad', 'Khammam', 'Karimnagar', 
        'Ramagundam', 'Mahbubnagar', 'Nalgonda', 'Adilabad', 'Suryapet'
    ],
    'Tripura': [
        'Agartala', 'Dharmanagar', 'Udaipur', 'Kailashahar', 'Belonia'
    ],
    'Uttar Pradesh': [
        'Lucknow', 'Kanpur', 'Ghaziabad', 'Agra', 'Varanasi', 
        'Meerut', 'Allahabad', 'Bareilly', 'Aligarh', 'Moradabad'
    ],
    'Uttarakhand': [
        'Dehradun', 'Haridwar', 'Roorkee', 'Haldwani', 'Rudrapur', 
        'Kashipur', 'Rishikesh', 'Pithoragarh', 'Jaspur', 'Manglaur'
    ],
    'West Bengal': [
        'Kolkata', 'Howrah', 'Durgapur', 'Asansol', 'Siliguri', 
        'Malda', 'Bardhaman', 'Baharampur', 'Habra', 'Kharagpur'
    ],
    'Delhi': [
        'New Delhi', 'North Delhi', 'South Delhi', 'East Delhi', 'West Delhi', 
        'Central Delhi', 'North East Delhi', 'North West Delhi', 'South East Delhi', 'South West Delhi'
    ],
    'Jammu and Kashmir': [
        'Srinagar', 'Jammu', 'Baramulla', 'Anantnag', 'Sopore', 
        'KathuaUdhampur', 'Punch', 'Rajauri', 'Kupwara'
    ],
    'Ladakh': [
        'Leh', 'Kargil', 'Nubra', 'Zanskar', 'Changthang'
    ],
    'Puducherry': [
        'Puducherry', 'Karaikal', 'Mahe', 'Yanam', 'Oulgaret'
    ]
}

def get_cities_by_state(state_name):
    """Get cities for a given state"""
    return INDIAN_STATES_CITIES.get(state_name, [])

def get_all_states():
    """Get all Indian states"""
    return list(INDIAN_STATES_CITIES.keys())

def get_state_city_choices():
    """Get formatted choices for forms"""
    choices = [('', 'Select City')]
    for state, cities in INDIAN_STATES_CITIES.items():
        for city in cities:
            choices.append((f"{city}, {state}", f"{city}, {state}"))
    return choices