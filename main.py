"""
Blockchain-Based Academic Transcript Management System
A secure, immutable system for issuing, storing, and verifying academic transcripts.

Requirements:
pip install flask hashlib json datetime uuid qrcode pillow

Run with: python blockchain_transcript_system.py
Access at: http://localhost:5000
"""

from flask import Flask, render_template_string, request, jsonify, send_file
import hashlib
import json
from datetime import datetime
import uuid
import qrcode
from io import BytesIO
import base64

app = Flask(_name_)

# ============== BLOCKCHAIN SIMULATION ==============

class Block:
    """Represents a block in the blockchain"""
    def _init_(self, index, timestamp, data, previous_hash):
        self.index = index
        self.timestamp = timestamp
        self.data = data
        self.previous_hash = previous_hash
        self.hash = self.calculate_hash()
    
    def calculate_hash(self):
        """Calculate SHA-256 hash of block"""
        block_string = json.dumps({
            "index": self.index,
            "timestamp": self.timestamp,
            "data": self.data,
            "previous_hash": self.previous_hash
        }, sort_keys=True)
        return hashlib.sha256(block_string.encode()).hexdigest()

class Blockchain:
    """Blockchain implementation for transcript management"""
    def _init_(self):
        self.chain = [self.create_genesis_block()]
        self.pending_transactions = []
    
    def create_genesis_block(self):
        """Create the first block"""
        return Block(0, str(datetime.now()), "Genesis Block", "0")
    
    def get_latest_block(self):
        """Get the most recent block"""
        return self.chain[-1]
    
    def add_block(self, data):
        """Add a new block to the chain"""
        new_block = Block(
            len(self.chain),
            str(datetime.now()),
            data,
            self.get_latest_block().hash
        )
        self.chain.append(new_block)
        return new_block
    
    def is_chain_valid(self):
        """Verify blockchain integrity"""
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            previous = self.chain[i-1]
            
            if current.hash != current.calculate_hash():
                return False
            if current.previous_hash != previous.hash:
                return False
        return True

# ============== SMART CONTRACT SIMULATION ==============

class TranscriptContract:
    """Smart contract for transcript management"""
    def _init_(self, blockchain):
        self.blockchain = blockchain
        self.transcripts = {}  # transcript_id -> transcript data
        self.user_roles = {
            "admin@university1.edu": "admin",
            "admin@university2.edu": "admin",
            "verifier@company.com": "verifier"
        }
        self.universities = {
            "UNI001": "Tech University",
            "UNI002": "Science Institute"
        }
    
    def has_permission(self, user_email, action):
        """Check if user has permission for action"""
        role = self.user_roles.get(user_email, "student")
        if action == "issue" and role == "admin":
            return True
        if action == "view":
            return True
        if action == "verify":
            return True
        return False
    
    def issue_transcript(self, student_data, issuer_email, university_id):
        """Issue a new transcript"""
        if not self.has_permission(issuer_email, "issue"):
            return {"success": False, "message": "Unauthorized: Only admins can issue transcripts"}
        
        # Generate unique transcript ID
        transcript_id = str(uuid.uuid4())[:8].upper()
        
        # Calculate document hash (simulated)
        document_content = json.dumps(student_data, sort_keys=True)
        document_hash = hashlib.sha256(document_content.encode()).hexdigest()
        
        # Store off-chain metadata simulation (IPFS)
        ipfs_hash = f"Qm{hashlib.sha256(document_content.encode()).hexdigest()[:44]}"
        
        # Create transcript record
        transcript = {
            "transcript_id": transcript_id,
            "student_name": student_data["student_name"],
            "student_id": student_data["student_id"],
            "university_id": university_id,
            "university_name": self.universities.get(university_id, "Unknown"),
            "degree": student_data["degree"],
            "major": student_data["major"],
            "graduation_date": student_data["graduation_date"],
            "cgpa": student_data["cgpa"],
            "courses": student_data["courses"],
            "document_hash": document_hash,
            "ipfs_hash": ipfs_hash,
            "issue_date": str(datetime.now()),
            "issued_by": issuer_email,
            "status": "active",
            "version": 1,
            "previous_versions": []
        }
        
        # Add to blockchain
        block = self.blockchain.add_block({
            "type": "ISSUE_TRANSCRIPT",
            "transcript_id": transcript_id,
            "document_hash": document_hash,
            "university_id": university_id,
            "timestamp": transcript["issue_date"]
        })
        
        transcript["block_index"] = block.index
        transcript["block_hash"] = block.hash
        
        self.transcripts[transcript_id] = transcript
        
        return {"success": True, "transcript_id": transcript_id, "data": transcript}
    
    def get_transcript(self, transcript_id):
        """Retrieve transcript by ID"""
        return self.transcripts.get(transcript_id)
    
    def verify_transcript(self, transcript_id, provided_hash=None):
        """Verify transcript authenticity"""
        transcript = self.transcripts.get(transcript_id)
        if not transcript:
            return {"valid": False, "message": "Transcript not found"}
        
        # Check if revoked
        if transcript["status"] == "revoked":
            return {"valid": False, "message": "Transcript has been revoked"}
        
        if transcript["status"] == "deprecated":
            return {
                "valid": True,
                "message": "Transcript is deprecated. A newer version exists.",
                "status": "deprecated"
            }
        
        # Verify hash if provided
        if provided_hash and provided_hash != transcript["document_hash"]:
            return {"valid": False, "message": "Document hash mismatch - transcript may be tampered"}
        
        # Verify blockchain integrity
        if not self.blockchain.is_chain_valid():
            return {"valid": False, "message": "Blockchain integrity compromised"}
        
        return {
            "valid": True,
            "message": "Transcript is authentic and valid",
            "transcript": transcript
        }
    
    def update_transcript(self, transcript_id, updated_data, issuer_email):
        """Create new version of transcript"""
        if not self.has_permission(issuer_email, "issue"):
            return {"success": False, "message": "Unauthorized"}
        
        old_transcript = self.transcripts.get(transcript_id)
        if not old_transcript:
            return {"success": False, "message": "Transcript not found"}
        
        # Mark old version as deprecated
        old_transcript["status"] = "deprecated"
        
        # Create new version
        new_transcript_id = str(uuid.uuid4())[:8].upper()
        
        document_content = json.dumps(updated_data, sort_keys=True)
        document_hash = hashlib.sha256(document_content.encode()).hexdigest()
        ipfs_hash = f"Qm{hashlib.sha256(document_content.encode()).hexdigest()[:44]}"
        
        new_transcript = {
            "transcript_id": new_transcript_id,
            "student_name": updated_data["student_name"],
            "student_id": old_transcript["student_id"],
            "university_id": old_transcript["university_id"],
            "university_name": old_transcript["university_name"],
            "degree": updated_data["degree"],
            "major": updated_data["major"],
            "graduation_date": updated_data["graduation_date"],
            "cgpa": updated_data["cgpa"],
            "courses": updated_data["courses"],
            "document_hash": document_hash,
            "ipfs_hash": ipfs_hash,
            "issue_date": str(datetime.now()),
            "issued_by": issuer_email,
            "status": "active",
            "version": old_transcript["version"] + 1,
            "previous_versions": old_transcript["previous_versions"] + [transcript_id]
        }
        
        # Add to blockchain
        block = self.blockchain.add_block({
            "type": "UPDATE_TRANSCRIPT",
            "new_transcript_id": new_transcript_id,
            "old_transcript_id": transcript_id,
            "document_hash": document_hash,
            "timestamp": new_transcript["issue_date"]
        })
        
        new_transcript["block_index"] = block.index
        new_transcript["block_hash"] = block.hash
        
        self.transcripts[new_transcript_id] = new_transcript
        
        return {"success": True, "transcript_id": new_transcript_id, "data": new_transcript}
    
    def revoke_transcript(self, transcript_id, issuer_email, reason):
        """Revoke a transcript"""
        if not self.has_permission(issuer_email, "issue"):
            return {"success": False, "message": "Unauthorized"}
        
        transcript = self.transcripts.get(transcript_id)
        if not transcript:
            return {"success": False, "message": "Transcript not found"}
        
        transcript["status"] = "revoked"
        transcript["revocation_reason"] = reason
        transcript["revoked_date"] = str(datetime.now())
        
        # Add to blockchain
        self.blockchain.add_block({
            "type": "REVOKE_TRANSCRIPT",
            "transcript_id": transcript_id,
            "reason": reason,
            "timestamp": transcript["revoked_date"]
        })
        
        return {"success": True, "message": "Transcript revoked successfully"}

# ============== INITIALIZE SYSTEM ==============

blockchain = Blockchain()
contract = TranscriptContract(blockchain)

# ============== QR CODE GENERATION ==============

def generate_qr_code(data):
    """Generate QR code for verification"""
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    
    return base64.b64encode(buffer.getvalue()).decode()

# ============== WEB INTERFACE (HTML/CSS/JS) ==============

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Blockchain Transcript System</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 1400px;
            margin: 0 auto;
        }
        
        header {
            text-align: center;
            color: white;
            margin-bottom: 40px;
            padding: 30px;
            background: rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
            border-radius: 20px;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
        }
        
        h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
            text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.2);
        }
        
        .subtitle {
            font-size: 1.1em;
            opacity: 0.9;
        }
        
        .tabs {
            display: flex;
            gap: 10px;
            margin-bottom: 30px;
            flex-wrap: wrap;
        }
        
        .tab-button {
            flex: 1;
            min-width: 150px;
            padding: 15px 30px;
            background: rgba(255, 255, 255, 0.2);
            backdrop-filter: blur(10px);
            border: 2px solid rgba(255, 255, 255, 0.3);
            border-radius: 15px;
            color: white;
            font-size: 1em;
            cursor: pointer;
            transition: all 0.3s ease;
            font-weight: 600;
        }
        
        .tab-button:hover {
            background: rgba(255, 255, 255, 0.3);
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(0, 0, 0, 0.2);
        }
        
        .tab-button.active {
            background: white;
            color: #667eea;
            border-color: white;
        }
        
        .tab-content {
            display: none;
            background: white;
            padding: 40px;
            border-radius: 20px;
            box-shadow: 0 10px 40px rgba(0, 0, 0, 0.2);
            animation: fadeIn 0.5s ease;
        }
        
        .tab-content.active {
            display: block;
        }
        
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(20px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        .form-group {
            margin-bottom: 25px;
        }
        
        label {
            display: block;
            margin-bottom: 8px;
            color: #333;
            font-weight: 600;
            font-size: 0.95em;
        }
        
        input, select, textarea {
            width: 100%;
            padding: 12px 15px;
            border: 2px solid #e0e0e0;
            border-radius: 10px;
            font-size: 1em;
            transition: all 0.3s ease;
            font-family: inherit;
        }
        
        input:focus, select:focus, textarea:focus {
            outline: none;
            border-color: #667eea;
            box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
        }
        
        .btn {
            padding: 14px 30px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 10px;
            font-size: 1em;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
        }
        
        .btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(102, 126, 234, 0.6);
        }
        
        .btn:active {
            transform: translateY(0);
        }
        
        .btn-secondary {
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
            box-shadow: 0 4px 15px rgba(245, 87, 108, 0.4);
        }
        
        .btn-secondary:hover {
            box-shadow: 0 6px 20px rgba(245, 87, 108, 0.6);
        }
        
        .course-entry {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 10px;
            margin-bottom: 15px;
            border: 2px solid #e9ecef;
        }
        
        .course-row {
            display: grid;
            grid-template-columns: 2fr 1fr 1fr;
            gap: 15px;
            margin-bottom: 10px;
        }
        
        .result {
            margin-top: 30px;
            padding: 25px;
            border-radius: 15px;
            animation: slideIn 0.5s ease;
        }
        
        @keyframes slideIn {
            from { opacity: 0; transform: translateX(-20px); }
            to { opacity: 1; transform: translateX(0); }
        }
        
        .success {
            background: #d4edda;
            border: 2px solid #c3e6cb;
            color: #155724;
        }
        
        .error {
            background: #f8d7da;
            border: 2px solid #f5c6cb;
            color: #721c24;
        }
        
        .info {
            background: #d1ecf1;
            border: 2px solid #bee5eb;
            color: #0c5460;
        }
        
        .warning {
            background: #fff3cd;
            border: 2px solid #ffeaa7;
            color: #856404;
        }
        
        .transcript-card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 15px;
            margin-top: 20px;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
        }
        
        .transcript-card h3 {
            margin-bottom: 20px;
            padding-bottom: 15px;
            border-bottom: 2px solid rgba(255, 255, 255, 0.3);
        }
        
        .transcript-detail {
            display: grid;
            grid-template-columns: 200px 1fr;
            gap: 15px;
            margin-bottom: 12px;
            padding: 10px;
            background: rgba(255, 255, 255, 0.1);
            border-radius: 8px;
        }
        
        .transcript-detail strong {
            opacity: 0.9;
        }
        
        .courses-table {
            width: 100%;
            margin-top: 20px;
            background: white;
            color: #333;
            border-radius: 10px;
            overflow: hidden;
        }
        
        .courses-table th {
            background: #667eea;
            color: white;
            padding: 15px;
            text-align: left;
        }
        
        .courses-table td {
            padding: 12px 15px;
            border-bottom: 1px solid #e0e0e0;
        }
        
        .courses-table tr:last-child td {
            border-bottom: none;
        }
        
        .courses-table tr:hover {
            background: #f8f9fa;
        }
        
        .qr-code {
            text-align: center;
            margin-top: 30px;
            padding: 20px;
            background: white;
            border-radius: 15px;
        }
        
        .qr-code img {
            max-width: 300px;
            border: 5px solid #667eea;
            border-radius: 10px;
            padding: 10px;
        }
        
        .badge {
            display: inline-block;
            padding: 5px 12px;
            border-radius: 20px;
            font-size: 0.85em;
            font-weight: 600;
            text-transform: uppercase;
        }
        
        .badge-active {
            background: #28a745;
            color: white;
        }
        
        .badge-deprecated {
            background: #ffc107;
            color: #333;
        }
        
        .badge-revoked {
            background: #dc3545;
            color: white;
        }
        
        .blockchain-info {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 10px;
            margin-top: 20px;
            border-left: 4px solid #667eea;
        }
        
        .grid-2 {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
        }
        
        @media (max-width: 768px) {
            .grid-2, .course-row {
                grid-template-columns: 1fr;
            }
            
            .transcript-detail {
                grid-template-columns: 1fr;
            }
            
            h1 {
                font-size: 1.8em;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🎓 Blockchain Transcript System</h1>
            <p class="subtitle">Secure • Immutable • Verifiable</p>
        </header>
        
        <div class="tabs">
            <button class="tab-button active" onclick="showTab('issue')">Issue Transcript</button>
            <button class="tab-button" onclick="showTab('view')">View Transcript</button>
            <button class="tab-button" onclick="showTab('verify')">Verify Transcript</button>
            <button class="tab-button" onclick="showTab('update')">Update Transcript</button>
            <button class="tab-button" onclick="showTab('revoke')">Revoke Transcript</button>
            <button class="tab-button" onclick="showTab('blockchain')">Blockchain Info</button>
        </div>
        
        <!-- Issue Transcript Tab -->
        <div id="issue" class="tab-content active">
            <h2>📝 Issue New Transcript</h2>
            <form onsubmit="issueTranscript(event)">
                <div class="grid-2">
                    <div class="form-group">
                        <label>Student Name</label>
                        <input type="text" id="student_name" required>
                    </div>
                    <div class="form-group">
                        <label>Student ID</label>
                        <input type="text" id="student_id" required>
                    </div>
                </div>
                
                <div class="grid-2">
                    <div class="form-group">
                        <label>University</label>
                        <select id="university_id" required>
                            <option value="UNI001">Tech University</option>
                            <option value="UNI002">Science Institute</option>
                        </select>
                    </div>
                    <div class="form-group">
                        <label>Issuer Email</label>
                        <select id="issuer_email" required>
                            <option value="admin@university1.edu">admin@university1.edu</option>
                            <option value="admin@university2.edu">admin@university2.edu</option>
                        </select>
                    </div>
                </div>
                
                <div class="grid-2">
                    <div class="form-group">
                        <label>Degree</label>
                        <input type="text" id="degree" value="Bachelor of Technology" required>
                    </div>
                    <div class="form-group">
                        <label>Major</label>
                        <input type="text" id="major" required placeholder="e.g., Computer Science">
                    </div>
                </div>
                
                <div class="grid-2">
                    <div class="form-group">
                        <label>Graduation Date</label>
                        <input type="date" id="graduation_date" required>
                    </div>
                    <div class="form-group">
                        <label>CGPA</label>
                        <input type="number" id="cgpa" step="0.01" min="0" max="10" required>
                    </div>
                </div>
                
                <div class="form-group">
                    <label>Courses</label>
                    <div id="courses-container">
                        <div class="course-entry">
                            <div class="course-row">
                                <input type="text" placeholder="Course Name" class="course-name" required>
                                <input type="text" placeholder="Grade" class="course-grade" required>
                                <input type="number" placeholder="Credits" class="course-credits" min="1" max="6" required>
                            </div>
                        </div>
                    </div>
                    <button type="button" class="btn btn-secondary" onclick="addCourse()">+ Add Course</button>
                </div>
                
                <button type="submit" class="btn">🔒 Issue Transcript</button>
            </form>
            <div id="issue-result"></div>
        </div>
        
        <!-- View Transcript Tab -->
        <div id="view" class="tab-content">
            <h2>👁 View Transcript</h2>
            <div class="form-group">
                <label>Transcript ID</label>
                <input type="text" id="view_transcript_id" placeholder="Enter Transcript ID">
            </div>
            <button onclick="viewTranscript()" class="btn">View Transcript</button>
            <div id="view-result"></div>
        </div>
        
        <!-- Verify Transcript Tab -->
        <div id="verify" class="tab-content">
            <h2>✅ Verify Transcript</h2>
            <div class="form-group">
                <label>Transcript ID</label>
                <input type="text" id="verify_transcript_id" placeholder="Enter Transcript ID">
            </div>
            <div class="form-group">
                <label>Document Hash (Optional)</label>
                <input type="text" id="verify_hash" placeholder="Enter document hash to verify">
            </div>
            <button onclick="verifyTranscript()" class="btn">Verify Transcript</button>
            <div id="verify-result"></div>
        </div>
        
        <!-- Update Transcript Tab -->
        <div id="update" class="tab-content">
            <h2>🔄 Update Transcript (Create New Version)</h2>
            <p class="info" style="margin-bottom: 20px;">This will create a new version and mark the old one as deprecated.</p>
            
            <div class="form-group">
                <label>Original Transcript ID</label>
                <input type="text" id="update_transcript_id" required>
            </div>
            
            <div class="grid-2">
                <div class="form-group">
                    <label>Student Name</label>
                    <input type="text" id="update_student_name" required>
                </div>
                <div class="form-group">
                    <label>Issuer Email</label>
                    <select id="update_issuer_email" required>
                        <option value="admin@university1.edu">admin@university1.edu</option>
                        <option value="admin@university2.edu">admin@university2.edu</option>
                    </select>
                </div>
            </div>
            
            <div class="grid-2">
                <div class="form-group">
                    <label>Degree</label>
                    <input type="text" id="update_degree" value="Bachelor of Technology" required>
                </div>
                <div class="form-group">
                    <label>Major</label>
                    <input type="text" id="update_major" required>
                </div>
            </div>
            
            <div class="grid-2">
                <div class="form-group">
                    <label>Graduation Date</label>
                    <input type="date" id="update_graduation_date" required>
                </div>
                <div class="form-group">
                    <label>CGPA</label>
                    <input type="number" id="update_cgpa" step="0.01" min="0" max="10" required>
                </div>
            </div>
            
            <button onclick="updateTranscript()" class="btn">🔄 Create New Version</button>
            <div id="update-result"></div>
        </div>
        
        <!-- Revoke Transcript Tab -->
        <div id="revoke" class="tab-content">
            <h2>🚫 Revoke Transcript</h2>
            <div class="form-group">
                <label>Transcript ID</label>
                <input type="text" id="revoke_transcript_id" required>
            </div>
            <div class="form-group">
                <label>Issuer Email</label>
                <select id="revoke_issuer_email" required>
                    <option value="admin@university1.edu">admin@university1.edu</option>
                    <option value="admin@university2.edu">admin@university2.edu</option>
                </select>
            </div>
            <div class="form-group">
                <label>Reason for Revocation</label>
                <textarea id="revoke_reason" rows="4" required placeholder="Explain why this transcript is being revoked..."></textarea>
            </div>
            <button onclick="revokeTranscript()" class="btn btn-secondary">🚫 Revoke Transcript</button>
            <div id="revoke-result"></div>
        </div>
        
        <!-- Blockchain Info Tab -->
        <div id="blockchain" class="tab-content">
            <h2>⛓ Blockchain Information</h2>
            <button onclick="loadBlockchainInfo()" class="btn">Refresh Blockchain Data</button>
            <div id="blockchain-result"></div>
        </div>
    </div>
    
    <script>
        function showTab(tabName) {
            const tabs = document.querySelectorAll('.tab-content');
            const buttons = document.querySelectorAll('.tab-button');
            
            tabs.forEach(tab => tab.classList.remove('active'));
            buttons.forEach(btn => btn.classList.remove('active'));
            
            document.getElementById(tabName).classList.add('active');
            event.target.classList.add('active');
        }
        
        function addCourse() {
            const container = document.getElementById('courses-container');
            const courseEntry = document.createElement('div');
            courseEntry.className = 'course-entry';
            courseEntry.innerHTML = `
                <div class="course-row">
                    <input type="text" placeholder="Course Name" class="course-name" required>
                    <input type="text" placeholder="Grade" class="course-grade" required>
                    <input type="number" placeholder="Credits" class="course-credits" min="1" max="6" required>
                </div>
            `;
            container.appendChild(courseEntry);
        }
        
        function getCourses() {
            const courses = [];
            document.querySelectorAll('.course-entry').forEach(entry => {
                const name = entry.querySelector('.course-name').value;
                const grade = entry.querySelector('.course-grade').value;
                const credits = entry.querySelector('.course-credits').value;
                if (name && grade && credits) {
                    courses.push({ name, grade, credits: parseInt(credits) });
                }
            });
            return courses;
        }
        
        async function issueTranscript(event) {
            event.preventDefault();
            
            const data = {
                student_name: document.getElementById('student_name').value,
                student_id: document.getElementById('student_id').value,
                degree: document.getElementById('degree').value,
                major: document.getElementById('major').value,
                graduation_date: document.getElementById('graduation_date').value,
                cgpa: parseFloat(document.getElementById('cgpa').value),
                courses: getCourses()
            };
            
            const university_id = document.getElementById('university_id').value;
            const issuer_email = document.getElementById('issuer_email').value;
            
            try {
                const response = await fetch('/api/issue', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ student_data: data, issuer_email, university_id })
                });
                
                const result = await response.json();
                
                if (result.success) {
                    document.getElementById('issue-result').innerHTML = `
                        <div class="result success">
                            <h3>✅ Transcript Issued Successfully!</h3>
                            <p><strong>Transcript ID:</strong> ${result.transcript_id}</p>
                            <p><strong>Block Index:</strong> ${result.data.block_index}</p>
                            <p><strong>Block Hash:</strong> ${result.data.block_hash.substring(0, 16)}...</p>
                            <div class="qr-code">
                                <h4>QR Code for Verification</h4>
                                <img src="data:image/png;base64,${result.qr_code}" alt="QR Code">
                                <p>Scan to verify: ${result.transcript_id}</p>
                            </div>
                        </div>
                    `;
                } else {
                    document.getElementById('issue-result').innerHTML = `
                        <div class="result error">
                            <h3>❌ Error</h3>
                            <p>${result.message}</p>
                        </div>
                    `;
                }
            } catch (error) {
                document.getElementById('issue-result').innerHTML = `
                    <div class="result error">
                        <h3>❌ Error</h3>
                        <p>${error.message}</p>
                    </div>
                `;
            }
        }
        
        async function viewTranscript() {
            const transcript_id = document.getElementById('view_transcript_id').value;
            
            if (!transcript_id) {
                alert('Please enter a Transcript ID');
                return;
            }
            
            try {
                const response = await fetch(/api/view/${transcript_id});
                const result = await response.json();
                
                if (result.success) {
                    const t = result.transcript;
                    const statusBadge = t.status === 'active' ? 'badge-active' : 
                                       t.status === 'deprecated' ? 'badge-deprecated' : 'badge-revoked';
                    
                    let coursesHTML = `
                        <table class="courses-table">
                            <thead>
                                <tr>
                                    <th>Course Name</th>
                                    <th>Grade</th>
                                    <th>Credits</th>
                                </tr>
                            </thead>
                            <tbody>
                    `;
                    
                    t.courses.forEach(course => {
                        coursesHTML += `
                            <tr>
                                <td>${course.name}</td>
                                <td>${course.grade}</td>
                                <td>${course.credits}</td>
                            </tr>
                        `;
                    });
                    
                    coursesHTML += '</tbody></table>';
                    
                    document.getElementById('view-result').innerHTML = `
                        <div class="transcript-card">
                            <h3>🎓 Academic Transcript</h3>
                            <div class="transcript-detail">
                                <strong>Transcript ID:</strong>
                                <span>${t.transcript_id}</span>
                            </div>
                            <div class="transcript-detail">
                                <strong>Status:</strong>
                                <span><span class="badge ${statusBadge}">${t.status}</span></span>
                            </div>
                            <div class="transcript-detail">
                                <strong>Student Name:</strong>
                                <span>${t.student_name}</span>
                            </div>
                            <div class="transcript-detail">
                                <strong>Student ID:</strong>
                                <span>${t.student_id}</span>
                            </div>
                            <div class="transcript-detail">
                                <strong>University:</strong>
                                <span>${t.university_name} (${t.university_id})</span>
                            </div>
                            <div class="transcript-detail">
                                <strong>Degree:</strong>
                                <span>${t.degree}</span>
                            </div>
                            <div class="transcript-detail">
                                <strong>Major:</strong>
                                <span>${t.major}</span>
                            </div>
                            <div class="transcript-detail">
                                <strong>CGPA:</strong>
                                <span>${t.cgpa}</span>
                            </div>
                            <div class="transcript-detail">
                                <strong>Graduation Date:</strong>
                                <span>${t.graduation_date}</span>
                            </div>
                            <div class="transcript-detail">
                                <strong>Issue Date:</strong>
                                <span>${t.issue_date.substring(0, 19)}</span>
                            </div>
                            <div class="transcript-detail">
                                <strong>Issued By:</strong>
                                <span>${t.issued_by}</span>
                            </div>
                            <div class="transcript-detail">
                                <strong>Version:</strong>
                                <span>${t.version}</span>
                            </div>
                            ${coursesHTML}
                        </div>
                        <div class="blockchain-info">
                            <h4>🔐 Blockchain Verification</h4>
                            <p><strong>Block Index:</strong> ${t.block_index}</p>
                            <p><strong>Block Hash:</strong> ${t.block_hash}</p>
                            <p><strong>Document Hash:</strong> ${t.document_hash}</p>
                            <p><strong>IPFS Hash:</strong> ${t.ipfs_hash}</p>
                        </div>
                    `;
                } else {
                    document.getElementById('view-result').innerHTML = `
                        <div class="result error">
                            <h3>❌ Error</h3>
                            <p>${result.message}</p>
                        </div>
                    `;
                }
            } catch (error) {
                document.getElementById('view-result').innerHTML = `
                    <div class="result error">
                        <h3>❌ Error</h3>
                        <p>${error.message}</p>
                    </div>
                `;
            }
        }
        
        async function verifyTranscript() {
            const transcript_id = document.getElementById('verify_transcript_id').value;
            const hash = document.getElementById('verify_hash').value;
            
            if (!transcript_id) {
                alert('Please enter a Transcript ID');
                return;
            }
            
            try {
                const response = await fetch('/api/verify', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ transcript_id, provided_hash: hash || null })
                });
                
                const result = await response.json();
                
                let resultClass = result.valid ? 'success' : 'error';
                if (result.status === 'deprecated') {
                    resultClass = 'warning';
                }
                
                let detailsHTML = '';
                if (result.valid && result.transcript) {
                    const t = result.transcript;
                    detailsHTML = `
                        <div class="blockchain-info">
                            <h4>📋 Transcript Details</h4>
                            <p><strong>Student:</strong> ${t.student_name} (${t.student_id})</p>
                            <p><strong>University:</strong> ${t.university_name}</p>
                            <p><strong>Degree:</strong> ${t.degree} in ${t.major}</p>
                            <p><strong>CGPA:</strong> ${t.cgpa}</p>
                            <p><strong>Issued:</strong> ${t.issue_date.substring(0, 19)}</p>
                            <p><strong>Status:</strong> <span class="badge badge-${t.status}">${t.status}</span></p>
                        </div>
                    `;
                }
                
                document.getElementById('verify-result').innerHTML = `
                    <div class="result ${resultClass}">
                        <h3>${result.valid ? '✅' : '❌'} Verification Result</h3>
                        <p>${result.message}</p>
                        ${detailsHTML}
                    </div>
                `;
            } catch (error) {
                document.getElementById('verify-result').innerHTML = `
                    <div class="result error">
                        <h3>❌ Error</h3>
                        <p>${error.message}</p>
                    </div>
                `;
            }
        }
        
        async function updateTranscript() {
            const transcript_id = document.getElementById('update_transcript_id').value;
            const issuer_email = document.getElementById('update_issuer_email').value;
            
            const updated_data = {
                student_name: document.getElementById('update_student_name').value,
                degree: document.getElementById('update_degree').value,
                major: document.getElementById('update_major').value,
                graduation_date: document.getElementById('update_graduation_date').value,
                cgpa: parseFloat(document.getElementById('update_cgpa').value),
                courses: []  // Simplified for prototype
            };
            
            try {
                const response = await fetch('/api/update', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ transcript_id, updated_data, issuer_email })
                });
                
                const result = await response.json();
                
                if (result.success) {
                    document.getElementById('update-result').innerHTML = `
                        <div class="result success">
                            <h3>✅ Transcript Updated Successfully!</h3>
                            <p><strong>New Transcript ID:</strong> ${result.transcript_id}</p>
                            <p><strong>Version:</strong> ${result.data.version}</p>
                            <p><strong>Old Transcript ID:</strong> ${transcript_id} (marked as deprecated)</p>
                            <p class="info" style="margin-top: 15px;">The old transcript has been marked as deprecated. The new version is now active.</p>
                        </div>
                    `;
                } else {
                    document.getElementById('update-result').innerHTML = `
                        <div class="result error">
                            <h3>❌ Error</h3>
                            <p>${result.message}</p>
                        </div>
                    `;
                }
            } catch (error) {
                document.getElementById('update-result').innerHTML = `
                    <div class="result error">
                        <h3>❌ Error</h3>
                        <p>${error.message}</p>
                    </div>
                `;
            }
        }
        
        async function revokeTranscript() {
            const transcript_id = document.getElementById('revoke_transcript_id').value;
            const issuer_email = document.getElementById('revoke_issuer_email').value;
            const reason = document.getElementById('revoke_reason').value;
            
            if (!transcript_id || !reason) {
                alert('Please fill in all fields');
                return;
            }
            
            if (!confirm('Are you sure you want to revoke this transcript? This action will be recorded on the blockchain.')) {
                return;
            }
            
            try {
                const response = await fetch('/api/revoke', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ transcript_id, issuer_email, reason })
                });
                
                const result = await response.json();
                
                if (result.success) {
                    document.getElementById('revoke-result').innerHTML = `
                        <div class="result success">
                            <h3>✅ ${result.message}</h3>
                            <p>Transcript ID: ${transcript_id}</p>
                            <p>This revocation has been recorded on the blockchain.</p>
                        </div>
                    `;
                } else {
                    document.getElementById('revoke-result').innerHTML = `
                        <div class="result error">
                            <h3>❌ Error</h3>
                            <p>${result.message}</p>
                        </div>
                    `;
                }
            } catch (error) {
                document.getElementById('revoke-result').innerHTML = `
                    <div class="result error">
                        <h3>❌ Error</h3>
                        <p>${error.message}</p>
                    </div>
                `;
            }
        }
        
        async function loadBlockchainInfo() {
            try {
                const response = await fetch('/api/blockchain');
                const result = await response.json();
                
                let blocksHTML = '';
                result.chain.forEach(block => {
                    blocksHTML += `
                        <div class="blockchain-info">
                            <h4>Block #${block.index}</h4>
                            <p><strong>Hash:</strong> ${block.hash}</p>
                            <p><strong>Previous Hash:</strong> ${block.previous_hash}</p>
                            <p><strong>Timestamp:</strong> ${block.timestamp.substring(0, 19)}</p>
                            <p><strong>Data:</strong> ${JSON.stringify(block.data).substring(0, 100)}...</p>
                        </div>
                    `;
                });
                
                document.getElementById('blockchain-result').innerHTML = `
                    <div class="result info">
                        <h3>⛓ Blockchain Status</h3>
                        <p><strong>Total Blocks:</strong> ${result.total_blocks}</p>
                        <p><strong>Chain Valid:</strong> ${result.is_valid ? '✅ Yes' : '❌ No'}</p>
                        <p><strong>Total Transcripts:</strong> ${result.total_transcripts}</p>
                    </div>
                    ${blocksHTML}
                `;
            } catch (error) {
                document.getElementById('blockchain-result').innerHTML = `
                    <div class="result error">
                        <h3>❌ Error</h3>
                        <p>${error.message}</p>
                    </div>
                `;
            }
        }
    </script>
</body>
</html>
"""

# ============== FLASK ROUTES ==============

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/issue', methods=['POST'])
def api_issue():
    data = request.json
    result = contract.issue_transcript(
        data['student_data'],
        data['issuer_email'],
        data['university_id']
    )
    
    if result['success']:
        # Generate QR code
        qr_data = f"VERIFY:{result['transcript_id']}"
        qr_code = generate_qr_code(qr_data)
        result['qr_code'] = qr_code
    
    return jsonify(result)

@app.route('/api/view/<transcript_id>')
def api_view(transcript_id):
    transcript = contract.get_transcript(transcript_id)
    if transcript:
        return jsonify({"success": True, "transcript": transcript})
    return jsonify({"success": False, "message": "Transcript not found"})

@app.route('/api/verify', methods=['POST'])
def api_verify():
    data = request.json
    result = contract.verify_transcript(
        data['transcript_id'],
        data.get('provided_hash')
    )
    return jsonify(result)

@app.route('/api/update', methods=['POST'])
def api_update():
    data = request.json
    result = contract.update_transcript(
        data['transcript_id'],
        data['updated_data'],
        data['issuer_email']
    )
    return jsonify(result)

@app.route('/api/revoke', methods=['POST'])
def api_revoke():
    data = request.json
    result = contract.revoke_transcript(
        data['transcript_id'],
        data['issuer_email'],
        data['reason']
    )
    return jsonify(result)

@app.route('/api/blockchain')
def api_blockchain():
    return jsonify({
        "total_blocks": len(blockchain.chain),
        "is_valid": blockchain.is_chain_valid(),
        "total_transcripts": len(contract.transcripts),
        "chain": [{
            "index": block.index,
            "timestamp": block.timestamp,
            "hash": block.hash,
            "previous_hash": block.previous_hash,
            "data": block.data
        } for block in blockchain.chain]
    })

# ============== MAIN ==============

if _name_ == '_main_':
    print("\n" + "="*70)
    print("🎓 BLOCKCHAIN TRANSCRIPT MANAGEMENT SYSTEM")
    print("="*70)
    print("\n✅ System initialized successfully!")
    print("\n📊 Demo Credentials:")
    print("   University 1 Admin: admin@university1.edu")
    print("   University 2 Admin: admin@university2.edu")
    print("   Verifier: verifier@company.com")
    print("\n🔗 Starting web server...")
    print("   Access the system at: http://localhost:5000")
    print("\n⚠  This is a prototype - blockchain is simulated (not deployed)")
    print("="*70 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
