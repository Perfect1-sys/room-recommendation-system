from .models import Room
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel

def get_recommendations(user_requirements_text, location_filter=None, min_price=None, max_price=None, required_amenities=None):
    
    # 1. FETCH ALL ACTIVE ROOMS
    all_rooms = Room.objects.filter(is_active=True)
    
    # =========================================================
    # TIER 1: STRICT EXACT MATCHES
    # (Must match Location + Budget + ALL Amenities)
    # =========================================================
    exact_matches = all_rooms
    
    if location_filter:
        exact_matches = exact_matches.filter(location__iexact=location_filter)
        
    if min_price:
        try:
            exact_matches = exact_matches.filter(price__gte=int(min_price))
        except ValueError: pass
        
    if max_price:
        try:
            exact_matches = exact_matches.filter(price__lte=int(max_price))
        except ValueError: pass

    if required_amenities:
        for amenity in required_amenities:
            exact_matches = exact_matches.filter(amenities__icontains=amenity)

    # Save Exact Matches and their IDs to exclude them later
    exact_matches_list = list(exact_matches)
    exact_ids = [r.id for r in exact_matches_list]

    # =========================================================
    # PREPARE REMAINDER (All rooms minus exact matches)
    # =========================================================
    remaining_rooms = all_rooms.exclude(id__in=exact_ids)

    # =========================================================
    # TIER 2: HIGH PRIORITY (Same Location & Budget)
    # (Matches Location + Budget, but missed some amenities)
    # =========================================================
    tier2_matches = remaining_rooms
    
    if location_filter:
        tier2_matches = tier2_matches.filter(location__iexact=location_filter)
    
    if max_price:
        try:
            # Allow strict budget for Tier 2
            tier2_matches = tier2_matches.filter(price__lte=int(max_price))
        except ValueError: pass

    if min_price:
        try:
            tier2_matches = tier2_matches.filter(price__gte=int(min_price))
        except ValueError: pass

    # Convert Tier 2 to list
    tier2_list = list(tier2_matches)
    tier2_ids = [r.id for r in tier2_list]

    # =========================================================
    # TIER 3: AI / VIBE MATCH (The "Rest of the World")
    # (Different locations, similar descriptions, or "Near X")
    # =========================================================
    # Start with whatever is left (Total - Exact - Tier2)
    ai_candidates = remaining_rooms.exclude(id__in=tier2_ids)
    
    # For AI, we allow a slightly higher budget (+2000 Rs) to show good options nearby
    if max_price:
        try:
            ai_candidates = ai_candidates.filter(price__lte=int(max_price) + 2000)
        except ValueError: pass

    ai_recommendations = []

    if ai_candidates.exists():
        # --- TF-IDF ALGORITHM ---
        descriptions = [f"{room.location} {room.amenities} {room.description}" for room in ai_candidates]
        descriptions.insert(0, user_requirements_text) # Query at Index 0

        tfidf = TfidfVectorizer(stop_words='english')
        
        try:
            tfidf_matrix = tfidf.fit_transform(descriptions)
            cosine_sim = linear_kernel(tfidf_matrix[0:1], tfidf_matrix).flatten()
            
            # Get Top 5 Matches
            related_docs_indices = cosine_sim.argsort()[:-6:-1]
            related_docs_indices = [i-1 for i in related_docs_indices if i > 0]
            
            ai_candidates_list = list(ai_candidates)
            for i in related_docs_indices:
                if i < len(ai_candidates_list):
                    ai_recommendations.append(ai_candidates_list[i])
                    
        except ValueError:
            pass

    # =========================================================
    # FINAL MERGE
    # Exact Matches are returned separately.
    # "Recommended" = Tier 2 (Same Loc) + Tier 3 (AI)
    # =========================================================
    
    final_recommendations = tier2_list + ai_recommendations

    return exact_matches_list, final_recommendations