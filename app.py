from flask import Flask, render_template, jsonify
from datetime import datetime, timedelta
import random
import json

app = Flask(__name__)

# Fixed margin per vehicle (in ₹)
MARGIN_PER_VEHICLE = 18000

def generate_daily_data():
    """Generate realistic daily production data with losses"""
    
    # Target and actual
    target = 1000
    actual = random.randint(810, 890)
    
    # Calculate total loss
    total_loss = target - actual
    
    # Generate loss breakdown (ensures they sum to total_loss)
    loss_categories = [
        'Robot Breakdown',
        'Material Shortage',
        'Quality Rework',
        'Changeover Delay',
        'Minor Stops'
    ]
    
    # Generate random loss values that sum to total_loss
    loss_values = []
    remaining = total_loss
    
    for i in range(len(loss_categories) - 1):
        max_val = min(remaining - (len(loss_categories) - i - 1) * 5, remaining * 0.6)
        val = random.randint(10, int(max_val))
        loss_values.append(val)
        remaining -= val
    
    loss_values.append(remaining)  # Last one takes the remainder
    
    # Ensure no negative values
    loss_values = [max(0, v) for v in loss_values]
    
    # Create loss breakdown
    loss_breakdown = []
    for i, category in enumerate(loss_categories):
        if loss_values[i] > 0:
            loss_breakdown.append({
                'category': category,
                'units': loss_values[i],
                'percentage': round((loss_values[i] / total_loss) * 100, 1) if total_loss > 0 else 0,
                'financial_impact': loss_values[i] * MARGIN_PER_VEHICLE
            })
    
    # Sort by units lost (descending)
    loss_breakdown.sort(key=lambda x: x['units'], reverse=True)
    
    # Calculate totals
    total_financial_impact = total_loss * MARGIN_PER_VEHICLE
    
    # Generate line status
    lines = ['Line A - Frame Assembly', 'Line B - Powertrain', 'Line C - Final Assembly', 'Line D - Painting']
    statuses = ['Running', 'Stopped', 'Idle']
    line_status = []
    
    for line in lines:
        status = random.choices(statuses, weights=[0.6, 0.2, 0.2])[0]
        reason = None
        if status == 'Stopped':
            reason = random.choice(['Robot Breakdown', 'Material Shortage', 'Quality Issue', 'Tool Changeover'])
        elif status == 'Idle':
            reason = 'No production scheduled'
        
        # Get current output for this line (proportionate to total)
        line_output = random.randint(180, 240)
        
        line_status.append({
            'line': line,
            'status': status,
            'current_output': line_output,
            'target_today': 250,
            'downtime_reason': reason,
            'last_updated': datetime.now().strftime('%H:%M:%S')
        })
    
    return {
        'date': datetime.now().strftime('%d-%b-%Y'),
        'target': target,
        'actual': actual,
        'achievement': round((actual / target) * 100, 1),
        'total_loss': total_loss,
        'total_financial_impact': total_financial_impact,
        'margin_per_vehicle': MARGIN_PER_VEHICLE,
        'loss_breakdown': loss_breakdown,
        'line_status': line_status,
        'top_loss': loss_breakdown[0] if loss_breakdown else None
    }

@app.route('/')
def index():
    return render_template('index.html', 
                         last_update=datetime.now().strftime('%Y-%m-%d %H:%M:%S'))

@app.route('/api/dashboard_data')
def dashboard_data():
    data = generate_daily_data()
    return jsonify(data)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)