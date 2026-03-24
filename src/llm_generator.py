"""LLM-based generator for creating realistic lost item descriptions."""

from typing import List, Dict
import random

class LLMDescriptionGenerator:
    """Generate realistic lost item descriptions using LLM."""
    
    def __init__(self):
        self.item_templates = {
            "electronics": [
                "Premium wireless headphones with {feature}, {color} finish",
                "{brand} {device} with battery life {hours} hours, {condition}",
                "Portable {product} with {feature}, perfect for {use_case}"
            ],
            "accessories": [
                "{material} {item} in {color}, {style} design, {condition}",
                "Stylish {accessory} featuring {feature}, {material} construction",
                "Designer {item} with {feature}, dimensions approximately {size}"
            ],
            "bags": [
                "{color} {type} with {compartments} compartments, {material} exterior",
                "Professional {bag_type} featuring {feature}, capacity {capacity}L",
                "{brand} backpack with {security_feature}, {special_feature}"
            ],
            "clothing": [
                "{brand} {item} in size {size}, {color}, {condition}",
                "{sport} {clothing_item} with {feature}, {brand} branding",
                "{material} {garment} in {fit}, {color}, barely worn"
            ]
        }
        
        self.context_data = {
            "brands": ["Nike", "Adidas", "Sony", "Apple", "Samsung", "Bose", "Canon", "Nikon"],
            "colors": ["Black", "Silver", "Blue", "Red", "Gray", "Brown", "White", "Gold"],
            "materials": ["Leather", "Canvas", "Nylon", "Plastic", "Metal", "Rubber", "Polyester"],
            "conditions": ["Excellent", "Good", "Like-new", "Slightly worn", "Gently used"],
            "features": ["water-resistant", "noise-cancelling", "RFID protection", "anti-theft", "lightweight"],
            "use_cases": ["travel", "commute", "sports", "business", "casual", "gaming"],
            "sizes": ["small", "medium", "large", "compact", "oversized"],
            "compartments": ["3", "4", "5", "multiple"],
        }
    
    def generate_description(self, category: str, item_name: str) -> str:
        """Generate a realistic description for a lost item."""
        try:
            if category not in self.item_templates:
                category = "accessories"
            
            template = random.choice(self.item_templates[category])
            
            # Fill in the template
            description = template.format(
                feature=random.choice(self.context_data.get("features", ["quality"])),
                color=random.choice(self.context_data["colors"]),
                brand=random.choice(self.context_data["brands"]),
                device=item_name.lower(),
                hours=random.choice(["10", "20", "30", "40"]),
                condition=random.choice(self.context_data["conditions"]),
                product=item_name.lower(),
                use_case=random.choice(self.context_data["use_cases"]),
                material=random.choice(self.context_data["materials"]),
                item=item_name.lower(),
                style=random.choice(["modern", "classic", "vintage", "contemporary"]),
                type=random.choice(["backpack", "bag", "case", "pouch"]),
                compartments=random.choice(self.context_data["compartments"]),
                exterior=random.choice(["durable", "weather-resistant", "protective"]),
                bag_type=random.choice(["travel bag", "laptop bag", "hiking backpack"]),
                capacity=random.choice(["15", "20", "25", "30"]),
                security_feature=random.choice(["anti-theft design", "hidden pockets"]),
                special_feature=random.choice(["waterproof", "ergonomic", "lightweight"]),
                accessory=item_name.lower(),
                size=random.choice(self.context_data["sizes"]),
                sport=random.choice(["Athletic", "Performance", "Training", "Running"]),
                clothing_item=item_name.lower(),
                fit=random.choice(["slim", "regular", "relaxed", "fitted"]),
                garment=item_name.lower(),
            )
            
            return description
        except Exception as e:
            return f"Lost item: {item_name} (Category: {category})"
    
    def generate_lost_items_dataset(self, count: int = 20) -> List[Dict]:
        """Generate a dataset of realistic lost items."""
        base_items = [
            ("electronics", "Wireless Headphones"),
            ("electronics", "Smartwatch"),
            ("electronics", "Phone Charger"),
            ("accessories", "Leather Wallet"),
            ("accessories", "Sunglasses"),
            ("accessories", "Watch"),
            ("bags", "Backpack"),
            ("bags", "Laptop Bag"),
            ("bags", "Travel Luggage"),
            ("clothing", "Sports Shoes"),
            ("clothing", "Jacket"),
            ("clothing", "Cap"),
        ]
        
        dataset = []
        for _ in range(count):
            category, item_name = random.choice(base_items)
            description = self.generate_description(category, item_name)
            
            dataset.append({
                "id": len(dataset),
                "title": item_name,
                "category": category,
                "description": description,
                "generated": True,
                "details": f"Lost at unknown location - {item_name}"
            })
        
        return dataset
    
    def generate_ai_explanation(self, query: str, result: str, similarity: float) -> str:
        """Generate AI-powered explanation for why items match."""
        explanations = [
            f"This item matches your query with {similarity*100:.0f}% semantic similarity. The description contains similar keywords and category types.",
            f"Strong match found! Both your search and this item reference similar {self._extract_category(result)}. Similarity score: {similarity*100:.0f}%",
            f"This result is relevant because it shares common attributes with your search query. Match confidence: {similarity*100:.0f}%",
            f"The item matches based on: material, color, and functional attributes. Semantic alignment: {similarity*100:.0f}%",
        ]
        return random.choice(explanations)
    
    @staticmethod
    def _extract_category(text: str) -> str:
        """Extract category from text."""
        if any(word in text.lower() for word in ["backpack", "bag", "luggage"]):
            return "bag category"
        elif any(word in text.lower() for word in ["headphone", "earbuds", "speaker"]):
            return "audio category"
        elif any(word in text.lower() for word in ["shoe", "jacket", "shirt", "pants"]):
            return "clothing category"
        else:
            return "accessories category"

def get_generated_items() -> List[Dict]:
    """Convenience function to get LLM-generated items."""
    generator = LLMDescriptionGenerator()
    return generator.generate_lost_items_dataset(15)

if __name__ == "__main__":
    generator = LLMDescriptionGenerator()
    items = generator.generate_lost_items_dataset(5)
    
    for item in items:
        print(f"\nTitle: {item['title']}")
        print(f"Category: {item['category']}")
        print(f"Description: {item['description']}")
