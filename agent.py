"""
agent.py - Patient Appointment Scheduling Chat Agent
"""

from groq import Groq
from data import get_providers, get_provider_by_id
from validators import validate_address

class PatientChatAgent:
    def __init__(self, api_key):
        """Initialize agent with Groq API"""
        self.client = Groq(api_key=api_key)
        
        # Store all collected patient data
        self.patient_data = {
            "full_name": None,
            "date_of_birth": None,
            "insurance_payer": None,
            "insurance_id": None,
            "chief_complaint": None,
            "address": {
                "street": None,
                "city": None,
                "state": None,
                "zip": None,
                "validated": False,
                "formatted": None
            },
            "appointment": {
                "provider_id": None,
                "provider_name": None,
                "specialty": None,
                "datetime": None
            }
        }
        
        # Track which step we're on
        self.current_step = "greeting"
        
        # Store conversation history
        self.messages = []
    
    def get_system_prompt(self):
        """Return instructions for the LLM based on current step"""
        base = """You are a friendly medical scheduling assistant.
Collect patient info one piece at a time.
Be warm and brief (1-2 sentences)."""
        
        prompts = {
            "greeting": base + "\n\nGreet patient and ask for full name.",
            "name": base + "\n\nCollecting patient's full name.",
            "dob": base + "\n\nAsk for date of birth (MM/DD/YYYY).",
            "insurance_payer": base + "\n\nAsk for insurance company name.",
            "insurance_id": base + "\n\nAsk for insurance ID (optional).",
            "complaint": base + "\n\nAsk reason for visit.",
            "address": base + "\n\nAsk for complete address.",
            "provider": base + "\n\nHelp choose provider.",
            "confirmation": base + "\n\nConfirm all info."
        }
        
        return prompts.get(self.current_step, base)
    
    def chat(self, user_message):
        """Send message to Groq and get response"""
        try:
            # Add user message to history
            self.messages.append({
                "role": "user",
                "content": user_message
            })
            
            # Call Groq API
            response = self.client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": self.get_system_prompt()},
                    *self.messages
                ],
                temperature=0.7,
                max_tokens=150
            )
            
            # Extract AI's response
            assistant_message = response.choices[0].message.content
            
            # Add AI response to history
            self.messages.append({
                "role": "assistant",
                "content": assistant_message
            })
            
            return assistant_message
        
        except Exception as e:
            return f"Error: {str(e)}"
    
    def process_step(self, user_input):
        """
        Handle each conversation step with proper validation
        Returns: (continue_conversation, response_message)
        """
        
        # Import validators
        from validators import (
            validate_name, 
            validate_date_of_birth, 
            validate_insurance_payer,
            validate_insurance_id,
            validate_chief_complaint
        )
        
        # STEP 1: Greeting
        if self.current_step == "greeting":
            response = self.chat("Hello")
            self.current_step = "name"
            return True, response
        
        # STEP 2: Collect and validate name
        elif self.current_step == "name":
            # Skip empty input
            if not user_input.strip():
                return True, "I didn't catch that. Please tell me your full name."
            
            # Validate name
            validation = validate_name(user_input)
            if not validation["valid"]:
                return True, f"{validation['message']}\nPlease try again."
            
            self.patient_data["full_name"] = user_input.strip()
            self.current_step = "dob"
            return True, f"Thank you {self.patient_data['full_name']}. What's your date of birth? (MM/DD/YYYY)"
        
        # STEP 3: Collect and validate date of birth
        elif self.current_step == "dob":
            # Skip empty input
            if not user_input.strip():
                return True, "Please provide your date of birth in MM/DD/YYYY format."
            
            # Validate date
            validation = validate_date_of_birth(user_input.strip())
            if not validation["valid"]:
                return True, f"{validation['message']}\nPlease try again."
            
            self.patient_data["date_of_birth"] = user_input.strip()
            self.current_step = "insurance_payer"
            return True, "What's your insurance company? (e.g., Blue Cross, Aetna, UnitedHealthcare)"
        
        # STEP 4: Collect and validate insurance payer
        elif self.current_step == "insurance_payer":
            # Skip empty input
            if not user_input.strip():
                return True, "Please provide your insurance company name."
            
            # Validate payer name
            validation = validate_insurance_payer(user_input)
            if not validation["valid"]:
                return True, f"{validation['message']}\nPlease try again."
            
            self.patient_data["insurance_payer"] = user_input.strip()
            self.current_step = "insurance_id"
            return True, "Insurance ID number? (Type 'skip' if you don't have it)"
        
        # STEP 5: Collect and validate insurance ID (optional)
        elif self.current_step == "insurance_id":
            # Allow skipping
            if user_input.lower().strip() in ["skip", "no", ""]:
                self.patient_data["insurance_id"] = "Not provided"
                self.current_step = "complaint"
                return True, "What's the reason for your visit?"
            
            # Validate insurance ID if provided
            validation = validate_insurance_id(user_input)
            if not validation["valid"]:
                return True, f"{validation['message']}\nOr type 'skip' if you don't have it."
            
            self.patient_data["insurance_id"] = user_input.strip()
            self.current_step = "complaint"
            return True, "What's the reason for your visit?"
        
        # STEP 6: Collect and validate chief complaint
        elif self.current_step == "complaint":
            # Skip empty input
            if not user_input.strip():
                return True, "Please tell me why you'd like to see a doctor."
            
            # Validate complaint
            validation = validate_chief_complaint(user_input)
            if not validation["valid"]:
                return True, f"{validation['message']}\nPlease try again."
            
            self.patient_data["chief_complaint"] = user_input.strip()
            self.current_step = "address"
            return True, "I need your address.\nFormat: Street, City, State ZIP\nExample: 123 Main St, San Francisco, CA 94102"
        
        # STEP 7: Collect and validate address
        elif self.current_step == "address":
            # Skip empty input
            if not user_input.strip():
                return True, "Please provide your complete address."
            
            # Parse address
            parts = [p.strip() for p in user_input.split(",")]
            
            if len(parts) < 3:
                return True, "Please use format: Street, City, State ZIP\nExample: 123 Main St, San Francisco, CA 94102"
            
            street = parts[0]
            city = parts[1]
            
            # Split last part into state and ZIP
            last_part = parts[-1].split()
            if len(last_part) < 2:
                return True, "Include both state and ZIP code\nExample: CA 94102"
            
            state = last_part[0]
            zip_code = last_part[1]
            
            # Validate address
            validation = validate_address(street, city, state, zip_code)
            
            if not validation["valid"]:
                return True, f"{validation['message']}\nPlease try again."
            
            # Store validated address
            self.patient_data["address"]["street"] = street
            self.patient_data["address"]["city"] = city
            self.patient_data["address"]["state"] = state.upper()
            self.patient_data["address"]["zip"] = zip_code
            self.patient_data["address"]["validated"] = True
            self.patient_data["address"]["formatted"] = validation["formatted_address"]
            
            self.current_step = "provider"
            return True, self.show_providers()
        
        # STEP 8: Provider selection
        elif self.current_step == "provider":
            return self.handle_provider_selection(user_input)
        
        # STEP 9: Confirmation
        elif self.current_step == "confirmation":
            return False, self.show_confirmation()
        
        return True, "Something went wrong. Let's start over."
    
    def show_providers(self):
        """Display provider options"""
        providers = get_providers()
        
        msg = "\n" + "="*60 + "\n"
        msg += "AVAILABLE PROVIDERS\n"
        msg += "="*60 + "\n\n"
        
        for i, p in enumerate(providers, 1):
            msg += f"{i}. {p['name']} - {p['specialty']}\n"
            msg += "   Times:\n"
            for slot in p['available_slots']:
                msg += f"   • {slot}\n"
            msg += "\n"
        
        msg += "Select provider (1, 2, or 3):"
        return msg
    
    def handle_provider_selection(self, user_input):
        """Handle provider and time selection"""
        try:
            # First: select provider
            if self.patient_data["appointment"]["provider_id"] is None:
                num = int(user_input.strip())
                
                if num < 1 or num > 3:
                    return True, "Enter 1, 2, or 3"
                
                provider = get_provider_by_id(num)
                self.patient_data["appointment"]["provider_id"] = provider["id"]
                self.patient_data["appointment"]["provider_name"] = provider["name"]
                self.patient_data["appointment"]["specialty"] = provider["specialty"]
                
                msg = f"\n✓ Dr. {provider['name']} ({provider['specialty']})\n\n"
                msg += "Available times:\n"
                for i, slot in enumerate(provider['available_slots'], 1):
                    msg += f"{i}. {slot}\n"
                msg += "\nSelect time (1-4):"
                
                return True, msg
            
            # Second: select time
            else:
                num = int(user_input.strip())
                provider = get_provider_by_id(self.patient_data["appointment"]["provider_id"])
                
                if num < 1 or num > len(provider['available_slots']):
                    return True, f"Enter 1-{len(provider['available_slots'])}"
                
                slot = provider['available_slots'][num - 1]
                self.patient_data["appointment"]["datetime"] = slot
                
                self.current_step = "confirmation"
                return False, self.show_confirmation()
        
        except ValueError:
            return True, "Please enter a number"
    
    def show_confirmation(self):
        """Show final summary"""
        d = self.patient_data
        
        summary = "\n" + "="*60 + "\n"
        summary += "✓ APPOINTMENT CONFIRMED\n"
        summary += "="*60 + "\n\n"
        
        summary += "PATIENT:\n"
        summary += f"  Name: {d['full_name']}\n"
        summary += f"  DOB: {d['date_of_birth']}\n"
        summary += f"  Reason: {d['chief_complaint']}\n\n"
        
        summary += "INSURANCE:\n"
        summary += f"  Company: {d['insurance_payer']}\n"
        summary += f"  ID: {d['insurance_id']}\n\n"
        
        summary += "ADDRESS:\n"
        summary += f"  {d['address']['formatted']}\n\n"
        
        summary += "APPOINTMENT:\n"
        summary += f"  Provider: Dr. {d['appointment']['provider_name']}\n"
        summary += f"  Specialty: {d['appointment']['specialty']}\n"
        summary += f"  Time: {d['appointment']['datetime']}\n\n"
        
        summary += "="*60 + "\n"
        
        return summary

def main():
    """Run the chat agent"""
    print("="*60)
    print("PATIENT APPOINTMENT SCHEDULING")
    print("="*60)
    print("\nType 'quit' to exit\n")
    
    # Get API key
    api_key = input("Enter Groq API key: ").strip()
    
    if not api_key:
        print("Need API key!")
        return
    
    # Create agent
    agent = PatientChatAgent(api_key)
    
    # Start conversation
    continue_chat = True
    continue_chat, response = agent.process_step("")
    print(f"\nAgent: {response}\n")
    
    # Main loop
    while continue_chat:
        user_input = input("You: ").strip()
        
        if user_input.lower() == 'quit':
            print("\nGoodbye!")
            break
        
        if not user_input:
            continue
        
        continue_chat, response = agent.process_step(user_input)
        print(f"\n{response}\n")
    
    if not continue_chat and agent.current_step == "confirmation":
        print("\n✓ Appointment scheduled!")

if __name__ == "__main__":
    main()