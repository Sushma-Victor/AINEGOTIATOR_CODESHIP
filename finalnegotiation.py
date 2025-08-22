
import random
import json
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from enum import Enum
import math


class PersonalityType(Enum):
    AGGRESSIVE_TRADER = "aggressive_trader"
    SMOOTH_DIPLOMAT = "smooth_diplomat" 
    DATA_DRIVEN_ANALYST = "data_driven_analyst"
    SHREWD_BARGAINER = "shrewd_bargainer"


@dataclass
class NegotiationState:
    """Tracks the current state of negotiation"""
    round_count: int = 0
    last_offer: Optional[float] = None
    last_message: Optional[str] = None
    opponent_offers: List[float] = None
    my_offers: List[float] = None
    is_active: bool = True
    
    def __post_init__(self):
        if self.opponent_offers is None:
            self.opponent_offers = []
        if self.my_offers is None:
            self.my_offers = []


class Memory:
    """Concordia Memory component - stores negotiation history and patterns"""
    
    def __init__(self):
        self.negotiation_history: List[Dict[str, Any]] = []
        self.opponent_patterns: Dict[str, Any] = {
            "concession_rate": 0.0,
            "starting_position": None,
            "aggression_level": 0.5,
            "likely_limit": None
        }
    
    def add_interaction(self, round_num: int, my_offer: float, opponent_offer: Optional[float], 
                       message: str, opponent_message: Optional[str] = None):
        """Store interaction in memory"""
        interaction = {
            "round": round_num,
            "my_offer": my_offer,
            "opponent_offer": opponent_offer,
            "message": message,
            "opponent_message": opponent_message,
            "timestamp": round_num
        }
        self.negotiation_history.append(interaction)
    
    def analyze_opponent_pattern(self) -> Dict[str, Any]:
        """Analyze opponent's negotiation patterns"""
        if len(self.negotiation_history) < 2:
            return self.opponent_patterns
            
        offers = [h["opponent_offer"] for h in self.negotiation_history if h["opponent_offer"] is not None]
        if len(offers) >= 2:
            # Calculate concession rate
            concessions = []
            for i in range(1, len(offers)):
                concession = abs(offers[i] - offers[i-1]) / offers[i-1] if offers[i-1] != 0 else 0
                concessions.append(concession)
            
            self.opponent_patterns["concession_rate"] = sum(concessions) / len(concessions) if concessions else 0
            self.opponent_patterns["starting_position"] = offers[0] if offers else None
            
            # Estimate opponent's likely limit based on pattern
            if len(offers) >= 3:
                trend = (offers[-1] - offers[0]) / len(offers)
                self.opponent_patterns["likely_limit"] = offers[-1] + (trend * 3)  # Extrapolate
                
        return self.opponent_patterns


class Personality:
    """Concordia Personality component - defines agent behavior traits"""
    
    def __init__(self, personality_type: PersonalityType):
        self.type = personality_type
        self.traits = self._define_traits()
        
    def _define_traits(self) -> Dict[str, Any]:
        """Define personality traits based on type"""
        traits_map = {
            PersonalityType.AGGRESSIVE_TRADER: {
                "concession_rate": 0.03,  # Small concessions
                "opening_multiplier": 0.8,  # Start 20% away from limit
                "pressure_threshold": 0.7,  # Apply pressure when close to limit
                "catchphrases": [
                    "Let's cut to the chase",
                    "Time is money", 
                    "That's my final offer",
                    "Take it or leave it"
                ],
                "tone": "direct and assertive"
            },
            PersonalityType.SMOOTH_DIPLOMAT: {
                "concession_rate": 0.05,  # Moderate concessions
                "opening_multiplier": 0.85,
                "pressure_threshold": 0.8,
                "catchphrases": [
                    "I believe we can find common ground",
                    "Let's work together on this",
                    "I appreciate your position",
                    "Perhaps we could consider"
                ],
                "tone": "collaborative and respectful"
            },
            PersonalityType.DATA_DRIVEN_ANALYST: {
                "concession_rate": 0.04,
                "opening_multiplier": 0.9,  # Conservative start
                "pressure_threshold": 0.85,
                "catchphrases": [
                    "Based on market analysis",
                    "The data suggests",
                    "Looking at comparable transactions",
                    "From a statistical standpoint"
                ],
                "tone": "analytical and fact-based"
            },
            PersonalityType.SHREWD_BARGAINER: {
                "concession_rate": 0.02,  # Very small concessions
                "opening_multiplier": 0.75,
                "pressure_threshold": 0.6,
                "catchphrases": [
                    "I've seen better deals",
                    "You'll have to do better than that",
                    "I know what this is worth",
                    "I didn't come here to overpay"
                ],
                "tone": "skeptical and calculating"
            }
        }
        return traits_map[self.type]
    
    def get_catchphrase(self) -> str:
        """Get a random catchphrase for this personality"""
        return random.choice(self.traits["catchphrases"])
    
    def get_concession_rate(self, round_count: int) -> float:
        """Get concession rate adjusted for round count"""
        base_rate = self.traits["concession_rate"]
        # Increase concessions in later rounds
        if round_count >= 8:
            return base_rate * 2.5
        elif round_count >= 6:
            return base_rate * 1.8
        elif round_count >= 4:
            return base_rate * 1.3
        return base_rate


class Observation:
    """Concordia Observation component - processes opponent behavior"""
    
    def __init__(self):
        pass
    
    def analyze_offer(self, offer: float, previous_offers: List[float], 
                     role: str) -> Dict[str, Any]:
        """Analyze an opponent's offer"""
        analysis = {
            "is_reasonable": False,
            "concession_size": 0.0,
            "aggression_level": 0.5,
            "pattern": "unknown"
        }
        
        if not previous_offers:
            analysis["pattern"] = "opening_offer"
            return analysis
            
        if len(previous_offers) >= 1:
            last_offer = previous_offers[-1]
            if role == "buyer":  # Opponent is seller, higher offers are worse for us
                concession = (last_offer - offer) / last_offer if last_offer != 0 else 0
                analysis["is_reasonable"] = offer < last_offer  # Price went down
            else:  # Opponent is buyer, lower offers are worse for us
                concession = (offer - last_offer) / last_offer if last_offer != 0 else 0
                analysis["is_reasonable"] = offer > last_offer  # Price went up
                
            analysis["concession_size"] = abs(concession)
            
            # Determine aggression level
            if analysis["concession_size"] < 0.02:
                analysis["aggression_level"] = 0.8  # Very small concession = aggressive
            elif analysis["concession_size"] > 0.1:
                analysis["aggression_level"] = 0.2  # Large concession = accommodating
            else:
                analysis["aggression_level"] = 0.5
                
        return analysis


class Decision:
    """Concordia Decision component - makes negotiation decisions"""
    
    def __init__(self, personality: Personality):
        self.personality = personality
    
    def calculate_next_offer(self, current_limit: float, opponent_offer: float, 
                           round_count: int, role: str, previous_offers: List[float]) -> float:
        """Calculate the next offer to make"""
        concession_rate = self.personality.get_concession_rate(round_count)
        
        if not previous_offers:  # First offer
            multiplier = self.personality.traits["opening_multiplier"]
            if role == "buyer":
                return current_limit * multiplier  # Start below budget
            else:
                return current_limit / multiplier  # Start above minimum
        
        last_offer = previous_offers[-1]
        
        if role == "buyer":
            # Move toward opponent's offer, but not beyond our budget
            gap = abs(opponent_offer - last_offer)
            concession = gap * concession_rate
            next_offer = min(last_offer + concession, current_limit * 0.95)  # Stay below budget
        else:
            # Move toward opponent's offer, but not below our minimum
            gap = abs(last_offer - opponent_offer) 
            concession = gap * concession_rate
            next_offer = max(last_offer - concession, current_limit * 1.05)  # Stay above minimum
            
        return round(next_offer, 2)
    
    def should_accept_offer(self, offer: float, my_limit: float, role: str, 
                          round_count: int) -> bool:
        """Decide whether to accept an opponent's offer"""
        pressure_threshold = self.personality.traits["pressure_threshold"]
        
        if role == "buyer":
            # Accept if offer is at or below our budget
            limit_ratio = offer / my_limit if my_limit > 0 else float('inf')
            if limit_ratio <= pressure_threshold:
                return True
            # In later rounds, be more flexible
            if round_count >= 8 and limit_ratio <= 0.98:
                return True
        else:
            # Accept if offer is at or above our minimum
            limit_ratio = offer / my_limit if my_limit > 0 else 0
            if limit_ratio >= pressure_threshold:
                return True
            # In later rounds, be more flexible  
            if round_count >= 8 and limit_ratio >= 1.02:
                return True
                
        return False


class BuyerAgent:
    """
    AI Buyer Agent for negotiation hackathon.
    Tries to get the lowest price without exceeding budget.
    """
    
    def __init__(self, budget: float, personality_type: PersonalityType = PersonalityType.SHREWD_BARGAINER):
        self.budget = budget
        self.personality = Personality(personality_type)
        self.memory = Memory()
        self.observation = Observation()
        self.decision = Decision(self.personality)
        self.state = NegotiationState()
        
        # Internal tracking
        self._initial_budget = budget
        self._target_price = budget * 0.7  # Aim for 30% below budget
        
    def define_personality(self) -> Dict[str, Any]:
        """Define the buyer's personality traits"""
        return {
            "role": "buyer",
            "type": self.personality.type.value,
            "traits": self.personality.traits,
            "goal": f"Purchase item for significantly less than ${self.budget:.2f} budget"
        }
    
    def get_personality_prompt(self) -> str:
        """Get personality-specific prompt for LLaMA"""
        personality_desc = {
            PersonalityType.AGGRESSIVE_TRADER: "You are a direct, no-nonsense buyer who makes quick decisions and doesn't waste time. You're confident and assertive.",
            PersonalityType.SMOOTH_DIPLOMAT: "You are a collaborative buyer who believes in win-win negotiations. You're respectful but firm about your needs.",
            PersonalityType.DATA_DRIVEN_ANALYST: "You are a methodical buyer who relies on facts, data, and market research. You make logical, well-reasoned decisions.",
            PersonalityType.SHREWD_BARGAINER: "You are an experienced buyer who knows how to spot a good deal. You're skeptical of first offers and always look for better terms."
        }
        
        base_prompt = f"""You are a {personality_desc[self.personality.type]} 
        Your goal is to negotiate the best possible price as a buyer. 
        You have a budget but never reveal it. You want to pay as little as possible.
        Respond in character with the tone: {self.personality.traits['tone']}."""
        
        return base_prompt
    
    def query_llama(self, prompt: str) -> str:
        """
        Generate a negotiation response using the LLaMA-3 8B model.
        TODO: Replace placeholder with actual API call to LLaMA.
        """
        # Example integration:
        # from transformers import AutoTokenizer, AutoModelForCausalLM
        # tokenizer = AutoTokenizer.from_pretrained("meta-llama/Llama-3-8b-instruct")
        # model = AutoModelForCausalLM.from_pretrained("meta-llama/Llama-3-8b-instruct") 
        # inputs = tokenizer(prompt, return_tensors="pt").to("cuda")
        # outputs = model.generate(**inputs, max_new_tokens=200, temperature=0.7)
        # return tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        # Placeholder response that mimics personality
        personality_responses = {
            PersonalityType.AGGRESSIVE_TRADER: f"Look, I need to move fast on this. My offer is firm - {prompt}. Let's close this deal now.",
            PersonalityType.SMOOTH_DIPLOMAT: f"I appreciate you working with me on this. {prompt}. I believe we can find a mutually beneficial agreement.",
            PersonalityType.DATA_DRIVEN_ANALYST: f"Based on my analysis, {prompt}. The market data supports this valuation.",
            PersonalityType.SHREWD_BARGAINER: f"I've been in this business long enough to know value when I see it. {prompt}. You'll need to convince me this is worth more."
        }
        
        base_response = personality_responses.get(self.personality.type, prompt)
        return f"[LLAMA RESPONSE PLACEHOLDER]: {base_response}"
    
    def generate_opening_offer(self) -> Tuple[float, str]:
        """Generate the opening offer and message"""
        self.state.round_count = 1
        
        # Calculate opening offer - start low but reasonable
        opening_offer = self.decision.calculate_next_offer(
            self.budget, self.budget, 0, "buyer", []
        )
        
        self.state.my_offers.append(opening_offer)
        
        # Generate opening message
        catchphrase = self.personality.get_catchphrase()
        
        messages = {
            PersonalityType.AGGRESSIVE_TRADER: f"I'm interested in this item. {catchphrase}. I'll offer ${opening_offer:.2f}.",
            PersonalityType.SMOOTH_DIPLOMAT: f"Hello! {catchphrase} here. I'd like to start our discussion at ${opening_offer:.2f}.",
            PersonalityType.DATA_DRIVEN_ANALYST: f"Good day. {catchphrase}, my initial offer is ${opening_offer:.2f}.",
            PersonalityType.SHREWD_BARGAINER: f"I'm considering this purchase. {catchphrase} - I'll start at ${opening_offer:.2f}."
        }
        
        message = messages[self.personality.type]
        
        # Store in memory
        self.memory.add_interaction(self.state.round_count, opening_offer, None, message)
        
        return opening_offer, message
    
    def respond_to_seller_offer(self, seller_offer: float, seller_message: str) -> Tuple[Optional[float], str, bool]:
        """
        Respond to seller's offer.
        Returns: (counter_offer, message, accepted)
        """
        self.state.round_count += 1
        self.state.opponent_offers.append(seller_offer)
        self.state.last_offer = seller_offer
        self.state.last_message = seller_message
        
        # Analyze the offer
        offer_analysis = self.observation.analyze_offer(
            seller_offer, self.state.opponent_offers[:-1], "buyer"
        )
        
        # Decide whether to accept
        should_accept = self.decision.should_accept_offer(
            seller_offer, self.budget, "buyer", self.state.round_count
        )
        
        if should_accept or self.state.round_count >= 10:
            # Accept the offer
            message = f"{self.personality.get_catchphrase()}! I accept your offer of ${seller_offer:.2f}. Deal!"
            self.state.is_active = False
            self.memory.add_interaction(self.state.round_count, None, seller_offer, message, seller_message)
            return None, message, True
        
        # Make counter offer
        counter_offer = self.decision.calculate_next_offer(
            self.budget, seller_offer, self.state.round_count, "buyer", self.state.my_offers
        )
        
        self.state.my_offers.append(counter_offer)
        
        # Generate response message
        if offer_analysis["concession_size"] < 0.03:  # Small concession
            if self.personality.type == PersonalityType.AGGRESSIVE_TRADER:
                message = f"That's barely a concession! I need to see ${counter_offer:.2f} or we're wasting time."
            elif self.personality.type == PersonalityType.SMOOTH_DIPLOMAT:
                message = f"I appreciate the movement, but I was hoping for more progress. How about ${counter_offer:.2f}?"
            elif self.personality.type == PersonalityType.DATA_DRIVEN_ANALYST:
                message = f"The data shows limited movement in your offer. Market value suggests ${counter_offer:.2f}."
            else:  # SHREWD_BARGAINER
                message = f"You'll have to do better than that. I'm thinking ${counter_offer:.2f}."
        else:  # Reasonable concession
            catchphrase = self.personality.get_catchphrase()
            if self.personality.type == PersonalityType.AGGRESSIVE_TRADER:
                message = f"Now we're getting somewhere. {catchphrase} - ${counter_offer:.2f}."
            elif self.personality.type == PersonalityType.SMOOTH_DIPLOMAT:
                message = f"Thank you for that adjustment. {catchphrase} at ${counter_offer:.2f}."
            elif self.personality.type == PersonalityType.DATA_DRIVEN_ANALYST:
                message = f"{catchphrase}. My counter-offer is ${counter_offer:.2f}."
            else:  # SHREWD_BARGAINER
                message = f"Better. {catchphrase}, but I'm at ${counter_offer:.2f}."
        
        # Add urgency in later rounds
        if self.state.round_count >= 7:
            message += " We need to wrap this up soon."
        
        # Store in memory
        self.memory.add_interaction(self.state.round_count, counter_offer, seller_offer, message, seller_message)
        
        return counter_offer, message, False


class SellerAgent:
    """
    AI Seller Agent for negotiation hackathon.
    Tries to get the highest price without going below minimum price.
    """
    
    def __init__(self, minimum_price: float, personality_type: PersonalityType = PersonalityType.SMOOTH_DIPLOMAT):
        self.minimum_price = minimum_price
        self.personality = Personality(personality_type)
        self.memory = Memory()
        self.observation = Observation()
        self.decision = Decision(self.personality)
        self.state = NegotiationState()
        
        # Internal tracking
        self._initial_minimum = minimum_price
        self._target_price = minimum_price * 1.4  # Aim for 40% above minimum
        
    def define_personality(self) -> Dict[str, Any]:
        """Define the seller's personality traits"""
        return {
            "role": "seller", 
            "type": self.personality.type.value,
            "traits": self.personality.traits,
            "goal": f"Sell item for significantly more than ${self.minimum_price:.2f} minimum"
        }
    
    def get_personality_prompt(self) -> str:
        """Get personality-specific prompt for LLaMA"""
        personality_desc = {
            PersonalityType.AGGRESSIVE_TRADER: "You are a confident seller who knows your product's worth and isn't afraid to hold firm on pricing.",
            PersonalityType.SMOOTH_DIPLOMAT: "You are a professional seller who builds relationships and finds win-win solutions while maximizing value.",
            PersonalityType.DATA_DRIVEN_ANALYST: "You are a seller who uses market data, comparables, and analytical reasoning to justify your pricing.",
            PersonalityType.SHREWD_BARGAINER: "You are an experienced seller who understands buyer psychology and uses strategic concessions to maximize profit."
        }
        
        base_prompt = f"""You are a {personality_desc[self.personality.type]}
        Your goal is to negotiate the highest possible price as a seller.
        You have a minimum price but never reveal it. You want to sell for as much as possible.
        Respond in character with the tone: {self.personality.traits['tone']}."""
        
        return base_prompt
    
    def query_llama(self, prompt: str) -> str:
        """
        Generate a negotiation response using the LLaMA-3 8B model.
        TODO: Replace placeholder with actual API call to LLaMA.
        """
        # Example integration:
        # from transformers import AutoTokenizer, AutoModelForCausalLM
        # tokenizer = AutoTokenizer.from_pretrained("meta-llama/Llama-3-8b-instruct")
        # model = AutoModelForCausalLM.from_pretrained("meta-llama/Llama-3-8b-instruct")
        # inputs = tokenizer(prompt, return_tensors="pt").to("cuda") 
        # outputs = model.generate(**inputs, max_new_tokens=200, temperature=0.7)
        # return tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        # Placeholder response that mimics personality
        personality_responses = {
            PersonalityType.AGGRESSIVE_TRADER: f"Listen, I know what this is worth. {prompt}. That's the price - take it or leave it.",
            PersonalityType.SMOOTH_DIPLOMAT: f"I understand your position. {prompt}. Let's find a price that works for both of us.",
            PersonalityType.DATA_DRIVEN_ANALYST: f"Looking at market comparables, {prompt}. The data clearly supports this valuation.",
            PersonalityType.SHREWD_BARGAINER: f"I appreciate your interest, but {prompt}. This is a quality item that commands premium pricing."
        }
        
        base_response = personality_responses.get(self.personality.type, prompt)
        return f"[LLAMA RESPONSE PLACEHOLDER]: {base_response}"
    
    def generate_opening_offer(self) -> Tuple[float, str]:
        """Generate the opening offer and message"""
        self.state.round_count = 1
        
        # Calculate opening offer - start high but reasonable
        opening_offer = self.decision.calculate_next_offer(
            self.minimum_price, self.minimum_price, 0, "seller", []
        )
        
        self.state.my_offers.append(opening_offer)
        
        # Generate opening message
        catchphrase = self.personality.get_catchphrase()
        
        messages = {
            PersonalityType.AGGRESSIVE_TRADER: f"You're looking at a quality item here. {catchphrase}. Price is ${opening_offer:.2f}.",
            PersonalityType.SMOOTH_DIPLOMAT: f"Thank you for your interest! {catchphrase} - I'm asking ${opening_offer:.2f}.",
            PersonalityType.DATA_DRIVEN_ANALYST: f"Welcome! {catchphrase}, this item is priced at ${opening_offer:.2f}.",
            PersonalityType.SHREWD_BARGAINER: f"You've got good taste. {catchphrase} - this one's ${opening_offer:.2f}."
        }
        
        message = messages[self.personality.type]
        
        # Store in memory
        self.memory.add_interaction(self.state.round_count, opening_offer, None, message)
        
        return opening_offer, message
    
    def respond_to_buyer_offer(self, buyer_offer: float, buyer_message: str) -> Tuple[Optional[float], str, bool]:
        """
        Respond to buyer's offer.
        Returns: (counter_offer, message, accepted)
        """
        self.state.round_count += 1
        self.state.opponent_offers.append(buyer_offer)
        self.state.last_offer = buyer_offer
        self.state.last_message = buyer_message
        
        # Analyze the offer
        offer_analysis = self.observation.analyze_offer(
            buyer_offer, self.state.opponent_offers[:-1], "seller"
        )
        
        # Decide whether to accept
        should_accept = self.decision.should_accept_offer(
            buyer_offer, self.minimum_price, "seller", self.state.round_count
        )
        
        if should_accept or self.state.round_count >= 10:
            # Accept the offer
            message = f"{self.personality.get_catchphrase()}! You've got a deal at ${buyer_offer:.2f}."
            self.state.is_active = False
            self.memory.add_interaction(self.state.round_count, None, buyer_offer, message, buyer_message)
            return None, message, True
        
        # Make counter offer
        counter_offer = self.decision.calculate_next_offer(
            self.minimum_price, buyer_offer, self.state.round_count, "seller", self.state.my_offers
        )
        
        self.state.my_offers.append(counter_offer)
        
        # Generate response message based on offer quality
        if buyer_offer < self.minimum_price * 0.8:  # Very low offer
            if self.personality.type == PersonalityType.AGGRESSIVE_TRADER:
                message = f"Are you serious? That's insulting. This item is worth ${counter_offer:.2f}."
            elif self.personality.type == PersonalityType.SMOOTH_DIPLOMAT:
                message = f"I appreciate your interest, but we're quite far apart. Let's try ${counter_offer:.2f}."
            elif self.personality.type == PersonalityType.DATA_DRIVEN_ANALYST:
                message = f"Based on market analysis, that's significantly undervalued. I'm at ${counter_offer:.2f}."
            else:  # SHREWD_BARGAINER
                message = f"You'll have to do much better than that. I know what this is worth - ${counter_offer:.2f}."
        else:  # Reasonable offer
            if offer_analysis["concession_size"] > 0.05:  # Good concession from buyer
                catchphrase = self.personality.get_catchphrase()
                if self.personality.type == PersonalityType.AGGRESSIVE_TRADER:
                    message = f"That's more like it. {catchphrase} - I can come down to ${counter_offer:.2f}."
                elif self.personality.type == PersonalityType.SMOOTH_DIPLOMAT:
                    message = f"Now we're making progress! {catchphrase} - how about ${counter_offer:.2f}?"
                elif self.personality.type == PersonalityType.DATA_DRIVEN_ANALYST:
                    message = f"I appreciate the movement. {catchphrase} at ${counter_offer:.2f}."
                else:  # SHREWD_BARGAINER
                    message = f"Better. {catchphrase}, I can work with ${counter_offer:.2f}."
            else:  # Small concession from buyer
                if self.personality.type == PersonalityType.AGGRESSIVE_TRADER:
                    message = f"You need to show me you're serious. I'm at ${counter_offer:.2f}."
                elif self.personality.type == PersonalityType.SMOOTH_DIPLOMAT:
                    message = f"I'd like to meet you halfway. Can you consider ${counter_offer:.2f}?"
                elif self.personality.type == PersonalityType.DATA_DRIVEN_ANALYST:
                    message = f"Market conditions support ${counter_offer:.2f}. That's my counter-offer."
                else:  # SHREWD_BARGAINER
                    message = f"I can see you want this. Let's settle at ${counter_offer:.2f}."
        
        # Add urgency in later rounds
        if self.state.round_count >= 7:
            message += " I have other interested buyers, so let's close this soon."
        
        # Store in memory
        self.memory.add_interaction(self.state.round_count, counter_offer, buyer_offer, message, buyer_message)
        
        return counter_offer, message, False


#!/usr/bin/env python3
"""
Dual AI Negotiation Agents: BuyerAgent and SellerAgent
Built for hackathon competition using Google DeepMind's Concordia framework structure.
Both agents can negotiate independently against human or AI opponents.
"""

import random
import json
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from enum import Enum
import math


class PersonalityType(Enum):
    AGGRESSIVE_TRADER = "aggressive_trader"
    SMOOTH_DIPLOMAT = "smooth_diplomat" 
    DATA_DRIVEN_ANALYST = "data_driven_analyst"
    SHREWD_BARGAINER = "shrewd_bargainer"


@dataclass
class NegotiationState:
    """Tracks the current state of negotiation"""
    round_count: int = 0
    last_offer: Optional[float] = None
    last_message: Optional[str] = None
    opponent_offers: List[float] = None
    my_offers: List[float] = None
    is_active: bool = True
    
    def __post_init__(self):
        if self.opponent_offers is None:
            self.opponent_offers = []
        if self.my_offers is None:
            self.my_offers = []


class Memory:
    """Concordia Memory component - stores negotiation history and patterns"""
    
    def __init__(self):
        self.negotiation_history: List[Dict[str, Any]] = []
        self.opponent_patterns: Dict[str, Any] = {
            "concession_rate": 0.0,
            "starting_position": None,
            "aggression_level": 0.5,
            "likely_limit": None
        }
    
    def add_interaction(self, round_num: int, my_offer: float, opponent_offer: Optional[float], 
                       message: str, opponent_message: Optional[str] = None):
        """Store interaction in memory"""
        interaction = {
            "round": round_num,
            "my_offer": my_offer,
            "opponent_offer": opponent_offer,
            "message": message,
            "opponent_message": opponent_message,
            "timestamp": round_num
        }
        self.negotiation_history.append(interaction)
    
    def analyze_opponent_pattern(self) -> Dict[str, Any]:
        """Analyze opponent's negotiation patterns"""
        if len(self.negotiation_history) < 2:
            return self.opponent_patterns
            
        offers = [h["opponent_offer"] for h in self.negotiation_history if h["opponent_offer"] is not None]
        if len(offers) >= 2:
            # Calculate concession rate
            concessions = []
            for i in range(1, len(offers)):
                concession = abs(offers[i] - offers[i-1]) / offers[i-1] if offers[i-1] != 0 else 0
                concessions.append(concession)
            
            self.opponent_patterns["concession_rate"] = sum(concessions) / len(concessions) if concessions else 0
            self.opponent_patterns["starting_position"] = offers[0] if offers else None
            
            # Estimate opponent's likely limit based on pattern
            if len(offers) >= 3:
                trend = (offers[-1] - offers[0]) / len(offers)
                self.opponent_patterns["likely_limit"] = offers[-1] + (trend * 3)  # Extrapolate
                
        return self.opponent_patterns


class Personality:
    """Concordia Personality component - defines agent behavior traits"""
    
    def __init__(self, personality_type: PersonalityType):
        self.type = personality_type
        self.traits = self._define_traits()
        
    def _define_traits(self) -> Dict[str, Any]:
        """Define personality traits based on type"""
        traits_map = {
            PersonalityType.AGGRESSIVE_TRADER: {
                "concession_rate": 0.03,  # Small concessions
                "opening_multiplier": 0.8,  # Start 20% away from limit
                "pressure_threshold": 0.7,  # Apply pressure when close to limit
                "catchphrases": [
                    "Let's cut to the chase",
                    "Time is money", 
                    "That's my final offer",
                    "Take it or leave it"
                ],
                "tone": "direct and assertive"
            },
            PersonalityType.SMOOTH_DIPLOMAT: {
                "concession_rate": 0.05,  # Moderate concessions
                "opening_multiplier": 0.85,
                "pressure_threshold": 0.8,
                "catchphrases": [
                    "I believe we can find common ground",
                    "Let's work together on this",
                    "I appreciate your position",
                    "Perhaps we could consider"
                ],
                "tone": "collaborative and respectful"
            },
            PersonalityType.DATA_DRIVEN_ANALYST: {
                "concession_rate": 0.04,
                "opening_multiplier": 0.9,  # Conservative start
                "pressure_threshold": 0.85,
                "catchphrases": [
                    "Based on market analysis",
                    "The data suggests",
                    "Looking at comparable transactions",
                    "From a statistical standpoint"
                ],
                "tone": "analytical and fact-based"
            },
            PersonalityType.SHREWD_BARGAINER: {
                "concession_rate": 0.02,  # Very small concessions
                "opening_multiplier": 0.75,
                "pressure_threshold": 0.6,
                "catchphrases": [
                    "I've seen better deals",
                    "You'll have to do better than that",
                    "I know what this is worth",
                    "I didn't come here to overpay"
                ],
                "tone": "skeptical and calculating"
            }
        }
        return traits_map[self.type]
    
    def get_catchphrase(self) -> str:
        """Get a random catchphrase for this personality"""
        return random.choice(self.traits["catchphrases"])
    
    def get_concession_rate(self, round_count: int) -> float:
        """Get concession rate adjusted for round count"""
        base_rate = self.traits["concession_rate"]
        # Increase concessions in later rounds
        if round_count >= 8:
            return base_rate * 2.5
        elif round_count >= 6:
            return base_rate * 1.8
        elif round_count >= 4:
            return base_rate * 1.3
        return base_rate


class Observation:
    """Concordia Observation component - processes opponent behavior"""
    
    def __init__(self):
        pass
    
    def analyze_offer(self, offer: float, previous_offers: List[float], 
                     role: str) -> Dict[str, Any]:
        """Analyze an opponent's offer"""
        analysis = {
            "is_reasonable": False,
            "concession_size": 0.0,
            "aggression_level": 0.5,
            "pattern": "unknown"
        }
        
        if not previous_offers:
            analysis["pattern"] = "opening_offer"
            return analysis
            
        if len(previous_offers) >= 1:
            last_offer = previous_offers[-1]
            if role == "buyer":  # Opponent is seller, higher offers are worse for us
                concession = (last_offer - offer) / last_offer if last_offer != 0 else 0
                analysis["is_reasonable"] = offer < last_offer  # Price went down
            else:  # Opponent is buyer, lower offers are worse for us
                concession = (offer - last_offer) / last_offer if last_offer != 0 else 0
                analysis["is_reasonable"] = offer > last_offer  # Price went up
                
            analysis["concession_size"] = abs(concession)
            
            # Determine aggression level
            if analysis["concession_size"] < 0.02:
                analysis["aggression_level"] = 0.8  # Very small concession = aggressive
            elif analysis["concession_size"] > 0.1:
                analysis["aggression_level"] = 0.2  # Large concession = accommodating
            else:
                analysis["aggression_level"] = 0.5
                
        return analysis


class Decision:
    """Concordia Decision component - makes negotiation decisions"""
    
    def __init__(self, personality: Personality):
        self.personality = personality
    
    def calculate_next_offer(self, current_limit: float, opponent_offer: float, 
                           round_count: int, role: str, previous_offers: List[float]) -> float:
        """Calculate the next offer to make"""
        concession_rate = self.personality.get_concession_rate(round_count)
        
        if not previous_offers:  # First offer
            multiplier = self.personality.traits["opening_multiplier"]
            if role == "buyer":
                return current_limit * multiplier  # Start below budget
            else:
                return current_limit / multiplier  # Start above minimum
        
        last_offer = previous_offers[-1]
        
        if role == "buyer":
            # Move toward opponent's offer, but not beyond our budget
            gap = abs(opponent_offer - last_offer)
            concession = gap * concession_rate
            next_offer = min(last_offer + concession, current_limit * 0.95)  # Stay below budget
        else:
            # Move toward opponent's offer, but not below our minimum
            gap = abs(last_offer - opponent_offer) 
            concession = gap * concession_rate
            next_offer = max(last_offer - concession, current_limit * 1.05)  # Stay above minimum
            
        return round(next_offer, 2)
    
    def should_accept_offer(self, offer: float, my_limit: float, role: str, 
                          round_count: int) -> bool:
        """Decide whether to accept an opponent's offer"""
        pressure_threshold = self.personality.traits["pressure_threshold"]
        
        if role == "buyer":
            # Accept if offer is at or below our budget
            limit_ratio = offer / my_limit if my_limit > 0 else float('inf')
            if limit_ratio <= pressure_threshold:
                return True
            # In later rounds, be more flexible
            if round_count >= 8 and limit_ratio <= 0.98:
                return True
        else:
            # Accept if offer is at or above our minimum
            limit_ratio = offer / my_limit if my_limit > 0 else 0
            if limit_ratio >= pressure_threshold:
                return True
            # In later rounds, be more flexible  
            if round_count >= 8 and limit_ratio >= 1.02:
                return True
                
        return False


class BuyerAgent:
    """
    AI Buyer Agent for negotiation hackathon.
    Tries to get the lowest price without exceeding budget.
    """
    
    def __init__(self, budget: float, personality_type: PersonalityType = PersonalityType.SHREWD_BARGAINER):
        self.budget = budget
        self.personality = Personality(personality_type)
        self.memory = Memory()
        self.observation = Observation()
        self.decision = Decision(self.personality)
        self.state = NegotiationState()
        
        # Internal tracking
        self._initial_budget = budget
        self._target_price = budget * 0.7  # Aim for 30% below budget
        
    def define_personality(self) -> Dict[str, Any]:
        """Define the buyer's personality traits"""
        return {
            "role": "buyer",
            "type": self.personality.type.value,
            "traits": self.personality.traits,
            "goal": f"Purchase item for significantly less than ${self.budget:.2f} budget"
        }
    
    def get_personality_prompt(self) -> str:
        """Get personality-specific prompt for LLaMA"""
        personality_desc = {
            PersonalityType.AGGRESSIVE_TRADER: "You are a direct, no-nonsense buyer who makes quick decisions and doesn't waste time. You're confident and assertive.",
            PersonalityType.SMOOTH_DIPLOMAT: "You are a collaborative buyer who believes in win-win negotiations. You're respectful but firm about your needs.",
            PersonalityType.DATA_DRIVEN_ANALYST: "You are a methodical buyer who relies on facts, data, and market research. You make logical, well-reasoned decisions.",
            PersonalityType.SHREWD_BARGAINER: "You are an experienced buyer who knows how to spot a good deal. You're skeptical of first offers and always look for better terms."
        }
        
        base_prompt = f"""You are a {personality_desc[self.personality.type]} 
        Your goal is to negotiate the best possible price as a buyer. 
        You have a budget but never reveal it. You want to pay as little as possible.
        Respond in character with the tone: {self.personality.traits['tone']}."""
        
        return base_prompt
    
    def query_llama(self, prompt: str) -> str:
        """
        Generate a negotiation response using the LLaMA-3 8B model.
        TODO: Replace placeholder with actual API call to LLaMA.
        """
        # Example integration:
        # from transformers import AutoTokenizer, AutoModelForCausalLM
        # tokenizer = AutoTokenizer.from_pretrained("meta-llama/Llama-3-8b-instruct")
        # model = AutoModelForCausalLM.from_pretrained("meta-llama/Llama-3-8b-instruct") 
        # inputs = tokenizer(prompt, return_tensors="pt").to("cuda")
        # outputs = model.generate(**inputs, max_new_tokens=200, temperature=0.7)
        # return tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        # Placeholder response that mimics personality
        personality_responses = {
            PersonalityType.AGGRESSIVE_TRADER: f"Look, I need to move fast on this. My offer is firm - {prompt}. Let's close this deal now.",
            PersonalityType.SMOOTH_DIPLOMAT: f"I appreciate you working with me on this. {prompt}. I believe we can find a mutually beneficial agreement.",
            PersonalityType.DATA_DRIVEN_ANALYST: f"Based on my analysis, {prompt}. The market data supports this valuation.",
            PersonalityType.SHREWD_BARGAINER: f"I've been in this business long enough to know value when I see it. {prompt}. You'll need to convince me this is worth more."
        }
        
        base_response = personality_responses.get(self.personality.type, prompt)
        return f"[LLAMA RESPONSE PLACEHOLDER]: {base_response}"
    
    def generate_opening_offer(self) -> Tuple[float, str]:
        """Generate the opening offer and message"""
        self.state.round_count = 1
        
        # Calculate opening offer - start low but reasonable
        opening_offer = self.decision.calculate_next_offer(
            self.budget, self.budget, 0, "buyer", []
        )
        
        self.state.my_offers.append(opening_offer)
        
        # Generate opening message
        catchphrase = self.personality.get_catchphrase()
        
        messages = {
            PersonalityType.AGGRESSIVE_TRADER: f"I'm interested in this item. {catchphrase}. I'll offer ${opening_offer:.2f}.",
            PersonalityType.SMOOTH_DIPLOMAT: f"Hello! {catchphrase} here. I'd like to start our discussion at ${opening_offer:.2f}.",
            PersonalityType.DATA_DRIVEN_ANALYST: f"Good day. {catchphrase}, my initial offer is ${opening_offer:.2f}.",
            PersonalityType.SHREWD_BARGAINER: f"I'm considering this purchase. {catchphrase} - I'll start at ${opening_offer:.2f}."
        }
        
        message = messages[self.personality.type]
        
        # Store in memory
        self.memory.add_interaction(self.state.round_count, opening_offer, None, message)
        
        return opening_offer, message
    
    def respond_to_seller_offer(self, seller_offer: float, seller_message: str) -> Tuple[Optional[float], str, bool]:
        """
        Respond to seller's offer.
        Returns: (counter_offer, message, accepted)
        """
        self.state.round_count += 1
        self.state.opponent_offers.append(seller_offer)
        self.state.last_offer = seller_offer
        self.state.last_message = seller_message
        
        # Analyze the offer
        offer_analysis = self.observation.analyze_offer(
            seller_offer, self.state.opponent_offers[:-1], "buyer"
        )
        
        # Decide whether to accept
        should_accept = self.decision.should_accept_offer(
            seller_offer, self.budget, "buyer", self.state.round_count
        )
        
        if should_accept or self.state.round_count >= 10:
            # Accept the offer
            message = f"{self.personality.get_catchphrase()}! I accept your offer of ${seller_offer:.2f}. Deal!"
            self.state.is_active = False
            self.memory.add_interaction(self.state.round_count, None, seller_offer, message, seller_message)
            return None, message, True
        
        # Make counter offer
        counter_offer = self.decision.calculate_next_offer(
            self.budget, seller_offer, self.state.round_count, "buyer", self.state.my_offers
        )
        
        self.state.my_offers.append(counter_offer)
        
        # Generate response message
        if offer_analysis["concession_size"] < 0.03:  # Small concession
            if self.personality.type == PersonalityType.AGGRESSIVE_TRADER:
                message = f"That's barely a concession! I need to see ${counter_offer:.2f} or we're wasting time."
            elif self.personality.type == PersonalityType.SMOOTH_DIPLOMAT:
                message = f"I appreciate the movement, but I was hoping for more progress. How about ${counter_offer:.2f}?"
            elif self.personality.type == PersonalityType.DATA_DRIVEN_ANALYST:
                message = f"The data shows limited movement in your offer. Market value suggests ${counter_offer:.2f}."
            else:  # SHREWD_BARGAINER
                message = f"You'll have to do better than that. I'm thinking ${counter_offer:.2f}."
        else:  # Reasonable concession
            catchphrase = self.personality.get_catchphrase()
            if self.personality.type == PersonalityType.AGGRESSIVE_TRADER:
                message = f"Now we're getting somewhere. {catchphrase} - ${counter_offer:.2f}."
            elif self.personality.type == PersonalityType.SMOOTH_DIPLOMAT:
                message = f"Thank you for that adjustment. {catchphrase} at ${counter_offer:.2f}."
            elif self.personality.type == PersonalityType.DATA_DRIVEN_ANALYST:
                message = f"{catchphrase}. My counter-offer is ${counter_offer:.2f}."
            else:  # SHREWD_BARGAINER
                message = f"Better. {catchphrase}, but I'm at ${counter_offer:.2f}."
        
        # Add urgency in later rounds
        if self.state.round_count >= 7:
            message += " We need to wrap this up soon."
        
        # Store in memory
        self.memory.add_interaction(self.state.round_count, counter_offer, seller_offer, message, seller_message)
        
        return counter_offer, message, False


class SellerAgent:
    """
    AI Seller Agent for negotiation hackathon.
    Tries to get the highest price without going below minimum price.
    """
    
    def __init__(self, minimum_price: float, personality_type: PersonalityType = PersonalityType.SMOOTH_DIPLOMAT):
        self.minimum_price = minimum_price
        self.personality = Personality(personality_type)
        self.memory = Memory()
        self.observation = Observation()
        self.decision = Decision(self.personality)
        self.state = NegotiationState()
        
        # Internal tracking
        self._initial_minimum = minimum_price
        self._target_price = minimum_price * 1.4  # Aim for 40% above minimum
        
    def define_personality(self) -> Dict[str, Any]:
        """Define the seller's personality traits"""
        return {
            "role": "seller", 
            "type": self.personality.type.value,
            "traits": self.personality.traits,
            "goal": f"Sell item for significantly more than ${self.minimum_price:.2f} minimum"
        }
    
    def get_personality_prompt(self) -> str:
        """Get personality-specific prompt for LLaMA"""
        personality_desc = {
            PersonalityType.AGGRESSIVE_TRADER: "You are a confident seller who knows your product's worth and isn't afraid to hold firm on pricing.",
            PersonalityType.SMOOTH_DIPLOMAT: "You are a professional seller who builds relationships and finds win-win solutions while maximizing value.",
            PersonalityType.DATA_DRIVEN_ANALYST: "You are a seller who uses market data, comparables, and analytical reasoning to justify your pricing.",
            PersonalityType.SHREWD_BARGAINER: "You are an experienced seller who understands buyer psychology and uses strategic concessions to maximize profit."
        }
        
        base_prompt = f"""You are a {personality_desc[self.personality.type]}
        Your goal is to negotiate the highest possible price as a seller.
        You have a minimum price but never reveal it. You want to sell for as much as possible.
        Respond in character with the tone: {self.personality.traits['tone']}."""
        
        return base_prompt
    
    def query_llama(self, prompt: str) -> str:
        """
        Generate a negotiation response using the LLaMA-3 8B model.
        TODO: Replace placeholder with actual API call to LLaMA.
        """
        # Example integration:
        # from transformers import AutoTokenizer, AutoModelForCausalLM
        # tokenizer = AutoTokenizer.from_pretrained("meta-llama/Llama-3-8b-instruct")
        # model = AutoModelForCausalLM.from_pretrained("meta-llama/Llama-3-8b-instruct")
        # inputs = tokenizer(prompt, return_tensors="pt").to("cuda") 
        # outputs = model.generate(**inputs, max_new_tokens=200, temperature=0.7)
        # return tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        # Placeholder response that mimics personality
        personality_responses = {
            PersonalityType.AGGRESSIVE_TRADER: f"Listen, I know what this is worth. {prompt}. That's the price - take it or leave it.",
            PersonalityType.SMOOTH_DIPLOMAT: f"I understand your position. {prompt}. Let's find a price that works for both of us.",
            PersonalityType.DATA_DRIVEN_ANALYST: f"Looking at market comparables, {prompt}. The data clearly supports this valuation.",
            PersonalityType.SHREWD_BARGAINER: f"I appreciate your interest, but {prompt}. This is a quality item that commands premium pricing."
        }
        
        base_response = personality_responses.get(self.personality.type, prompt)
        return f"[LLAMA RESPONSE PLACEHOLDER]: {base_response}"
    
    def generate_opening_offer(self) -> Tuple[float, str]:
        """Generate the opening offer and message"""
        self.state.round_count = 1
        
        # Calculate opening offer - start high but reasonable
        opening_offer = self.decision.calculate_next_offer(
            self.minimum_price, self.minimum_price, 0, "seller", []
        )
        
        self.state.my_offers.append(opening_offer)
        
        # Generate opening message
        catchphrase = self.personality.get_catchphrase()
        
        messages = {
            PersonalityType.AGGRESSIVE_TRADER: f"You're looking at a quality item here. {catchphrase}. Price is ${opening_offer:.2f}.",
            PersonalityType.SMOOTH_DIPLOMAT: f"Thank you for your interest! {catchphrase} - I'm asking ${opening_offer:.2f}.",
            PersonalityType.DATA_DRIVEN_ANALYST: f"Welcome! {catchphrase}, this item is priced at ${opening_offer:.2f}.",
            PersonalityType.SHREWD_BARGAINER: f"You've got good taste. {catchphrase} - this one's ${opening_offer:.2f}."
        }
        
        message = messages[self.personality.type]
        
        # Store in memory
        self.memory.add_interaction(self.state.round_count, opening_offer, None, message)
        
        return opening_offer, message
    
    def respond_to_buyer_offer(self, buyer_offer: float, buyer_message: str) -> Tuple[Optional[float], str, bool]:
        """
        Respond to buyer's offer.
        Returns: (counter_offer, message, accepted)
        """
        self.state.round_count += 1
        self.state.opponent_offers.append(buyer_offer)
        self.state.last_offer = buyer_offer
        self.state.last_message = buyer_message
        
        # Analyze the offer
        offer_analysis = self.observation.analyze_offer(
            buyer_offer, self.state.opponent_offers[:-1], "seller"
        )
        
        # Decide whether to accept
        should_accept = self.decision.should_accept_offer(
            buyer_offer, self.minimum_price, "seller", self.state.round_count
        )
        
        if should_accept or self.state.round_count >= 10:
            # Accept the offer
            message = f"{self.personality.get_catchphrase()}! You've got a deal at ${buyer_offer:.2f}."
            self.state.is_active = False
            self.memory.add_interaction(self.state.round_count, None, buyer_offer, message, buyer_message)
            return None, message, True
        
        # Make counter offer
        counter_offer = self.decision.calculate_next_offer(
            self.minimum_price, buyer_offer, self.state.round_count, "seller", self.state.my_offers
        )
        
        self.state.my_offers.append(counter_offer)
        
        # Generate response message based on offer quality
        if buyer_offer < self.minimum_price * 0.8:  # Very low offer
            if self.personality.type == PersonalityType.AGGRESSIVE_TRADER:
                message = f"Are you serious? That's insulting. This item is worth ${counter_offer:.2f}."
            elif self.personality.type == PersonalityType.SMOOTH_DIPLOMAT:
                message = f"I appreciate your interest, but we're quite far apart. Let's try ${counter_offer:.2f}."
            elif self.personality.type == PersonalityType.DATA_DRIVEN_ANALYST:
                message = f"Based on market analysis, that's significantly undervalued. I'm at ${counter_offer:.2f}."
            else:  # SHREWD_BARGAINER
                message = f"You'll have to do much better than that. I know what this is worth - ${counter_offer:.2f}."
        else:  # Reasonable offer
            if offer_analysis["concession_size"] > 0.05:  # Good concession from buyer
                catchphrase = self.personality.get_catchphrase()
                if self.personality.type == PersonalityType.AGGRESSIVE_TRADER:
                    message = f"That's more like it. {catchphrase} - I can come down to ${counter_offer:.2f}."
                elif self.personality.type == PersonalityType.SMOOTH_DIPLOMAT:
                    message = f"Now we're making progress! {catchphrase} - how about ${counter_offer:.2f}?"
                elif self.personality.type == PersonalityType.DATA_DRIVEN_ANALYST:
                    message = f"I appreciate the movement. {catchphrase} at ${counter_offer:.2f}."
                else:  # SHREWD_BARGAINER
                    message = f"Better. {catchphrase}, I can work with ${counter_offer:.2f}."
            else:  # Small concession from buyer
                if self.personality.type == PersonalityType.AGGRESSIVE_TRADER:
                    message = f"You need to show me you're serious. I'm at ${counter_offer:.2f}."
                elif self.personality.type == PersonalityType.SMOOTH_DIPLOMAT:
                    message = f"I'd like to meet you halfway. Can you consider ${counter_offer:.2f}?"
                elif self.personality.type == PersonalityType.DATA_DRIVEN_ANALYST:
                    message = f"Market conditions support ${counter_offer:.2f}. That's my counter-offer."
                else:  # SHREWD_BARGAINER
                    message = f"I can see you want this. Let's settle at ${counter_offer:.2f}."
        
        # Add urgency in later rounds
        if self.state.round_count >= 7:
            message += " I have other interested buyers, so let's close this soon."
        
        # Store in memory
        self.memory.add_interaction(self.state.round_count, counter_offer, buyer_offer, message, buyer_message)
        
        return counter_offer, message, False


def mock_opponent_buyer(seller_offer: float, round_count: int, target_price: float = 100.0) -> Tuple[float, str]:
    """Mock buyer opponent for testing seller agent"""
    # Simple mock buyer that starts low and gradually increases
    base_offer = target_price * 0.6  # Start at 60% of target
    increment = (target_price * 0.3) / 10  # Increase by 3% each round
    offer = base_offer + (increment * round_count)
    
    messages = [
        f"I'm interested, but ${offer:.2f} is my budget.",
        f"How about ${offer:.2f}? That's fair.",
        f"I can go up to ${offer:.2f}, but that's my limit.",
        f"My final offer is ${offer:.2f}. Take it or leave it."
    ]
    
    message = random.choice(messages)
    return offer, message


def test_agents():
    """
    Test function to run sample negotiations for both BuyerAgent and SellerAgent
    """
    print("="*60)
    print("TESTING NEGOTIATION AGENTS")
    print("="*60)
    
    # Test 1: BuyerAgent vs Mock Seller
    print("\n" + "="*40)
    print("TEST 1: BUYER AGENT vs MOCK SELLER")
    print("="*40)
    
    buyer = BuyerAgent(budget=120.0, personality_type=PersonalityType.SHREWD_BARGAINER)
    print(f"Buyer Personality: {buyer.define_personality()}")
    print(f"Buyer Budget: ${buyer.budget:.2f} (hidden from seller)")
    
    # Buyer makes opening offer
    buyer_offer, buyer_msg = buyer.generate_opening_offer()
    print(f"\nRound 1 - Buyer: ${buyer_offer:.2f}")
    print(f"Message: {buyer_msg}")
    
    # Run negotiation rounds
    for round_num in range(2, 6):
        # Mock seller responds
        seller_offer, seller_msg = mock_opponent_seller(buyer_offer, round_num, target_price=130.0)
        print(f"\nRound {round_num} - Mock Seller: ${seller_offer:.2f}")
        print(f"Message: {seller_msg}")
        
        # Buyer responds
        buyer_offer, buyer_msg, accepted = buyer.respond_to_seller_offer(seller_offer, seller_msg)
        
        if accepted:
            print(f"\nRound {round_num} - DEAL ACCEPTED!")
            print(f"Final Price: ${seller_offer:.2f}")
            print(f"Buyer Message: {buyer_msg}")
            break
        else:
            print(f"\nRound {round_num} - Buyer Counter: ${buyer_offer:.2f}")
            print(f"Message: {buyer_msg}")
    
    # Test 2: SellerAgent vs Mock Buyer
    print("\n" + "="*40)
    print("TEST 2: SELLER AGENT vs MOCK BUYER")
    print("="*40)
    
    seller = SellerAgent(minimum_price=80.0, personality_type=PersonalityType.SMOOTH_DIPLOMAT)
    print(f"Seller Personality: {seller.define_personality()}")
    print(f"Seller Minimum: ${seller.minimum_price:.2f} (hidden from buyer)")
    
    # Seller makes opening offer
    seller_offer, seller_msg = seller.generate_opening_offer()
    print(f"\nRound 1 - Seller: ${seller_offer:.2f}")
    print(f"Message: {seller_msg}")
    
    # Run negotiation rounds
    for round_num in range(2, 6):
        # Mock buyer responds
        buyer_offer, buyer_msg = mock_opponent_buyer(seller_offer, round_num, target_price=100.0)
        print(f"\nRound {round_num} - Mock Buyer: ${buyer_offer:.2f}")
        print(f"Message: {buyer_msg}")
        
        # Seller responds
        seller_offer, seller_msg, accepted = seller.respond_to_buyer_offer(buyer_offer, buyer_msg)
        
        if accepted:
            print(f"\nRound {round_num} - DEAL ACCEPTED!")
            print(f"Final Price: ${buyer_offer:.2f}")
            print(f"Seller Message: {seller_msg}")
            break
        else:
            print(f"\nRound {round_num} - Seller Counter: ${seller_offer:.2f}")
            print(f"Message: {seller_msg}")
    
    # Test 3: Agent vs Agent Negotiation
    print("\n" + "="*40)
    print("TEST 3: BUYER AGENT vs SELLER AGENT")
    print("="*40)
    
    test_buyer = BuyerAgent(budget=150.0, personality_type=PersonalityType.DATA_DRIVEN_ANALYST)
    test_seller = SellerAgent(minimum_price=90.0, personality_type=PersonalityType.AGGRESSIVE_TRADER)
    
    print(f"Buyer: {test_buyer.personality.type.value} (Budget: ${test_buyer.budget:.2f})")
    print(f"Seller: {test_seller.personality.type.value} (Minimum: ${test_seller.minimum_price:.2f})")
    
    # Seller starts
    current_offer, current_msg = test_seller.generate_opening_offer()
    print(f"\nRound 1 - Seller Opens: ${current_offer:.2f}")
    print(f"Message: {current_msg}")
    
    for round_num in range(2, 8):
        # Buyer responds
        buyer_counter, buyer_msg, buyer_accepted = test_buyer.respond_to_seller_offer(current_offer, current_msg)
        
        if buyer_accepted:
            print(f"\nRound {round_num} - BUYER ACCEPTS!")
            print(f"Final Price: ${current_offer:.2f}")
            print(f"Message: {buyer_msg}")
            break
        
        print(f"\nRound {round_num} - Buyer Counter: ${buyer_counter:.2f}")
        print(f"Message: {buyer_msg}")
        
        # Seller responds
        seller_counter, seller_msg, seller_accepted = test_seller.respond_to_buyer_offer(buyer_counter, buyer_msg)
        
        if seller_accepted:
            print(f"\nRound {round_num} - SELLER ACCEPTS!")
            print(f"Final Price: ${buyer_counter:.2f}")
            print(f"Message: {seller_msg}")
            break
        
        current_offer = seller_counter
        current_msg = seller_msg
        print(f"Round {round_num} - Seller Counter: ${seller_counter:.2f}")
        print(f"Message: {seller_msg}")
    
    # Test 4: Personality Comparison
    print("\n" + "="*40)
    print("TEST 4: PERSONALITY COMPARISON")
    print("="*40)
    
    personalities = [
        PersonalityType.AGGRESSIVE_TRADER,
        PersonalityType.SMOOTH_DIPLOMAT, 
        PersonalityType.DATA_DRIVEN_ANALYST,
        PersonalityType.SHREWD_BARGAINER
    ]
    
    print("Buyer Personalities:")
    for p in personalities:
        b = BuyerAgent(budget=100.0, personality_type=p)
        offer, msg = b.generate_opening_offer()
        print(f"  {p.value}: ${offer:.2f} - '{msg}'")
    
    print("\nSeller Personalities:")
    for p in personalities:
        s = SellerAgent(minimum_price=60.0, personality_type=p)
        offer, msg = s.generate_opening_offer()
        print(f"  {p.value}: ${offer:.2f} - '{msg}'")
    
    print("\n" + "="*60)
    print("TESTING COMPLETE")
    print("="*60)


def simulate_negotiation(buyer_budget: float, seller_minimum: float, 
                        buyer_personality: PersonalityType, seller_personality: PersonalityType,
                        max_rounds: int = 10) -> Dict[str, Any]:
    """
    Simulate a full negotiation between buyer and seller agents
    Returns detailed results of the negotiation
    """
    buyer = BuyerAgent(budget=buyer_budget, personality_type=buyer_personality)
    seller = SellerAgent(minimum_price=seller_minimum, personality_type=seller_personality)
    
    results = {
        "buyer_budget": buyer_budget,
        "seller_minimum": seller_minimum,
        "buyer_personality": buyer_personality.value,
        "seller_personality": seller_personality.value,
        "rounds": [],
        "deal_reached": False,
        "final_price": None,
        "winner": None,  # "buyer" if below midpoint, "seller" if above
        "efficiency": 0.0  # How close to the optimal middle price
    }
    
    # Seller makes opening offer
    current_offer, current_msg = seller.generate_opening_offer()
    results["rounds"].append({
        "round": 1,
        "agent": "seller",
        "offer": current_offer,
        "message": current_msg,
        "accepted": False
    })
    
    for round_num in range(2, max_rounds + 1):
        # Buyer responds
        buyer_counter, buyer_msg, buyer_accepted = buyer.respond_to_seller_offer(current_offer, current_msg)
        
        if buyer_accepted:
            results["deal_reached"] = True
            results["final_price"] = current_offer
            results["rounds"].append({
                "round": round_num,
                "agent": "buyer", 
                "offer": None,
                "message": buyer_msg,
                "accepted": True
            })
            break
        
        results["rounds"].append({
            "round": round_num,
            "agent": "buyer",
            "offer": buyer_counter,
            "message": buyer_msg,
            "accepted": False
        })
        
        # Seller responds
        seller_counter, seller_msg, seller_accepted = seller.respond_to_buyer_offer(buyer_counter, buyer_msg)
        
        if seller_accepted:
            results["deal_reached"] = True
            results["final_price"] = buyer_counter
            results["rounds"].append({
                "round": round_num,
                "agent": "seller",
                "offer": None, 
                "message": seller_msg,
                "accepted": True
            })
            break
        
        current_offer = seller_counter
        current_msg = seller_msg
        results["rounds"].append({
            "round": round_num,
            "agent": "seller",
            "offer": seller_counter,
            "message": seller_msg,
            "accepted": False
        })
    
    # Calculate results
    if results["deal_reached"]:
        midpoint = (buyer_budget + seller_minimum) / 2
        final_price = results["final_price"]
        
        # Determine winner (buyer wins if price < midpoint)
        results["winner"] = "buyer" if final_price < midpoint else "seller"
        
        # Calculate efficiency (0 = worst possible, 1 = optimal midpoint)
        max_distance = max(buyer_budget - midpoint, midpoint - seller_minimum)
        actual_distance = abs(final_price - midpoint)
        results["efficiency"] = 1 - (actual_distance / max_distance) if max_distance > 0 else 1
    
    return results


def run_personality_tournament():
    """
    Run a tournament between all personality types to see which performs best
    """
    print("\n" + "="*50)
    print("PERSONALITY TOURNAMENT")
    print("="*50)
    
    personalities = list(PersonalityType)
    buyer_wins = {p: 0 for p in personalities}
    seller_wins = {p: 0 for p in personalities}
    total_games = 0
    
    # Run all combinations
    for buyer_p in personalities:
        for seller_p in personalities:
            # Run multiple scenarios with different price ranges
            scenarios = [
                (100, 60),   # Easy negotiation space
                (120, 90),   # Medium negotiation space  
                (110, 100),  # Hard negotiation space
            ]
            
            for budget, minimum in scenarios:
                result = simulate_negotiation(budget, minimum, buyer_p, seller_p, max_rounds=8)
                
                if result["deal_reached"]:
                    total_games += 1
                    if result["winner"] == "buyer":
                        buyer_wins[buyer_p] += 1
                    else:
                        seller_wins[seller_p] += 1
    
    print(f"Total games played: {total_games}")
    print("\nBUYER PERSONALITY PERFORMANCE:")
    for p in personalities:
        win_rate = (buyer_wins[p] / total_games * 100) if total_games > 0 else 0
        print(f"  {p.value}: {buyer_wins[p]} wins ({win_rate:.1f}%)")
    
    print("\nSELLER PERSONALITY PERFORMANCE:")
    for p in personalities:
        win_rate = (seller_wins[p] / total_games * 100) if total_games > 0 else 0
        print(f"  {p.value}: {seller_wins[p]} wins ({win_rate:.1f}%)")
    
    # Find best performers
    best_buyer = max(buyer_wins, key=buyer_wins.get)
    best_seller = max(seller_wins, key=seller_wins.get)
    
    print(f"\nBEST BUYER PERSONALITY: {best_buyer.value} ({buyer_wins[best_buyer]} wins)")
    print(f"BEST SELLER PERSONALITY: {best_seller.value} ({seller_wins[best_seller]} wins)")


def manual_test():
    """Interactive manual testing function"""
    print("="*60)
    print("MANUAL NEGOTIATION TESTING")
    print("="*60)
    
    role = input("Choose role (buyer/seller): ").strip().lower()
    
    if role == "buyer":
        budget = float(input("Enter buyer budget: $"))
        personality_choice = input("Choose personality (aggressive_trader/smooth_diplomat/data_driven_analyst/shrewd_bargainer): ").strip().lower()
        
        personality_map = {
            "aggressive_trader": PersonalityType.AGGRESSIVE_TRADER,
            "smooth_diplomat": PersonalityType.SMOOTH_DIPLOMAT,
            "data_driven_analyst": PersonalityType.DATA_DRIVEN_ANALYST,
            "shrewd_bargainer": PersonalityType.SHREWD_BARGAINER
        }
        
        buyer = BuyerAgent(budget=budget, personality_type=personality_map.get(personality_choice, PersonalityType.SHREWD_BARGAINER))
        print(f"\nBuyer Agent created:")
        print(f"  Budget: ${budget:.2f}")
        print(f"  Personality: {buyer.personality.type.value}")
        
        # Buyer makes opening offer
        offer, msg = buyer.generate_opening_offer()
        print(f"\nRound {buyer.state.round_count} - Your Opening Offer: ${offer:.2f}")
        print(f"Message: {msg}")
        
        while buyer.state.is_active:
            try:
                seller_input = input("\nEnter seller's offer (or 'quit' to exit): ").strip()
                if seller_input.lower() == 'quit':
                    break
                
                seller_offer = float(seller_input)
                seller_msg = input("Enter seller's message: ")
                
                counter_offer, response_msg, accepted = buyer.respond_to_seller_offer(seller_offer, seller_msg)
                
                if accepted:
                    print(f"\nDEAL ACCEPTED! Final price: ${seller_offer:.2f}")
                    print(f"Your response: {response_msg}")
                    break
                else:
                    print(f"\nRound {buyer.state.round_count} - Your Counter Offer: ${counter_offer:.2f}")
                    print(f"Message: {response_msg}")
                    
            except ValueError:
                print("Please enter a valid number for the offer.")
            except KeyboardInterrupt:
                print("\nExiting...")
                break
    
    elif role == "seller":
        minimum = float(input("Enter seller minimum price: $"))
        personality_choice = input("Choose personality (aggressive_trader/smooth_diplomat/data_driven_analyst/shrewd_bargainer): ").strip().lower()
        
        personality_map = {
            "aggressive_trader": PersonalityType.AGGRESSIVE_TRADER,
            "smooth_diplomat": PersonalityType.SMOOTH_DIPLOMAT,
            "data_driven_analyst": PersonalityType.DATA_DRIVEN_ANALYST,
            "shrewd_bargainer": PersonalityType.SHREWD_BARGAINER
        }
        
        seller = SellerAgent(minimum_price=minimum, personality_type=personality_map.get(personality_choice, PersonalityType.SMOOTH_DIPLOMAT))
        print(f"\nSeller Agent created:")
        print(f"  Minimum Price: ${minimum:.2f}")
        print(f"  Personality: {seller.personality.type.value}")
        
        # Seller makes opening offer
        offer, msg = seller.generate_opening_offer()
        print(f"\nRound {seller.state.round_count} - Your Opening Offer: ${offer:.2f}")
        print(f"Message: {msg}")
        
        while seller.state.is_active:
            try:
                buyer_input = input("\nEnter buyer's offer (or 'quit' to exit): ").strip()
                if buyer_input.lower() == 'quit':
                    break
                
                buyer_offer = float(buyer_input)
                buyer_msg = input("Enter buyer's message: ")
                
                counter_offer, response_msg, accepted = seller.respond_to_buyer_offer(buyer_offer, buyer_msg)
                
                if accepted:
                    print(f"\nDEAL ACCEPTED! Final price: ${buyer_offer:.2f}")
                    print(f"Your response: {response_msg}")
                    break
                else:
                    print(f"\nRound {seller.state.round_count} - Your Counter Offer: ${counter_offer:.2f}")
                    print(f"Message: {response_msg}")
                    
            except ValueError:
                print("Please enter a valid number for the offer.")
            except KeyboardInterrupt:
                print("\nExiting...")
                break
    
    else:
        print("Invalid role. Please choose 'buyer' or 'seller'.")


if __name__ == "__main__":
    
    manual_test()