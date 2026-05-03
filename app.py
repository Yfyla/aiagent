from flask import Flask, render_template_string, jsonify
from agent import get_preparation_advice, send_macos_notification
from google_calendar import get_calendar_events

app = Flask(__name__)

# --- REDESIGNED GUI SECTION ---
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Yousaf's AI Agent</title>
    <style>
        /* Dark Theme Setup */
        body { 
            font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; 
            margin: 0; 
            padding: 40px; 
            background: radial-gradient(circle at top, #1a1a1a, #000000); 
            color: #ffffff; 
            min-height: 100vh;
        }

        .container { 
            max-width: 800px; 
            margin: auto; 
            text-align: center; 
        }

        h1 { 
            font-weight: 700; 
            letter-spacing: -1px; 
            margin-bottom: 40px;
            color: #ff3b3b;
            text-transform: uppercase;
        }

        /* The Red Button */
        button { 
            background: linear-gradient(135deg, #ff0000, #b30000); 
            color: white; 
            border: none; 
            padding: 18px 40px; 
            border-radius: 50px; 
            font-size: 16px; 
            font-weight: bold;
            cursor: pointer; 
            transition: all 0.3s ease;
            box-shadow: 0 4px 15px rgba(255, 0, 0, 0.3);
            text-transform: uppercase;
            letter-spacing: 1px;
        }

        button:hover { 
            background: linear-gradient(135deg, #ff3b3b, #ff0000); 
            transform: translateY(-3px); 
            box-shadow: 0 6px 20px rgba(255, 0, 0, 0.5);
        }

        button:active {
            transform: translateY(0);
        }

        /* Card Design (Glass-morphism) */
        .card { 
            background: rgba(255, 255, 255, 0.05); 
            backdrop-filter: blur(10px);
            padding: 25px; 
            margin-top: 20px; 
            border-radius: 16px; 
            text-align: left; 
            border: 1px solid rgba(255, 255, 255, 0.1);
            transition: transform 0.2s ease;
        }

        .card:hover {
            border-color: #ff3b3b;
            background: rgba(255, 255, 255, 0.08);
        }

        h3 { margin: 0 0 10px 0; color: #ff3b3b; }
        
        p { margin: 5px 0; color: #cccccc; font-size: 0.9em; }

        /* AI Prep Box */
        .prep { 
            background: rgba(255, 59, 59, 0.1); 
            padding: 15px; 
            border-radius: 8px; 
            margin-top: 15px; 
            font-size: 0.95em;
            border-left: 4px solid #ff3b3b;
            line-height: 1.5;
        }

        #loader { 
            display: none; 
            margin-top: 30px; 
            color: #ff3b3b; 
            font-weight: bold; 
            animation: pulse 1.5s infinite;
        }

        @keyframes pulse {
            0% { opacity: 0.5; }
            50% { opacity: 1; }
            100% { opacity: 0.5; }
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>AI Calendar Assistant</h1>
        <button onclick="fetchAndPrep()">Show me my events and preparations</button>
        
        <div id="loader">Syncing Google Calendar & generating AI advice...</div>
        
        <div id="event-list">
            <!-- Events will appear here dynamically -->
        </div>
    </div>

    <script>
        async function fetchAndPrep() {
            const loader = document.getElementById('loader');
            const list = document.getElementById('event-list');
            
            loader.style.display = 'block';
            list.innerHTML = '';

            try {
                const response = await fetch('/api/sync-events');
                const data = await response.json();
                
                loader.style.display = 'none';
                data.forEach(item => {
                    const div = document.createElement('div');
                    div.className = 'card';
                    div.innerHTML = `
                        <h3>${item.title}</h3>
                        <p><strong>Time:</strong> ${item.time}</p>
                        <div class="prep"><strong>AI Preparation:</strong> ${item.advice}</div>
                    `;
                    list.appendChild(div);
                });
            } catch (err) {
                alert("Error: Check if credentials.json is in your folder.");
                loader.style.display = 'none';
            }
        }
    </script>
</body>
</html>
"""
# --- END GUI SECTION ---

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/sync-events')
def sync_events():
    raw_events = get_calendar_events()
    final_list = []

    for event in raw_events:
        title = event.get('summary', 'No Title')
        start = event['start'].get('dateTime', event['start'].get('date'))
        advice = get_preparation_advice(title, start)
        send_macos_notification(f"Upcoming: {title}", advice)
        
        final_list.append({
            "title": title,
            "time": start,
            "advice": advice
        })

    return jsonify(final_list)

if __name__ == '__main__':
    app.run(debug=True, port=5000)