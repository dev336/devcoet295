class Property {
  final int id;
  final String title;
  final String companyName;
  final String location;
  final String address;
  final int rentPrice;
  final String priceDisplay;
  final int bedrooms;
  final int bathrooms;
  final String parking;
  final String petPolicy;
  final String amenities;
  final String description;
  final String imageUrl;
  final String sourceUrl;
  final String availability;
  final String sourceType;
  final String fetchedAt;

  Property({
    required this.id,
    required this.title,
    required this.companyName,
    required this.location,
    required this.address,
    required this.rentPrice,
    required this.priceDisplay,
    required this.bedrooms,
    required this.bathrooms,
    required this.parking,
    required this.petPolicy,
    required this.amenities,
    required this.description,
    required this.imageUrl,
    required this.sourceUrl,
    required this.availability,
    required this.sourceType,
    required this.fetchedAt,
  });

  factory Property.fromJson(Map<String, dynamic> json) {
    return Property(
      id: json['id'] is int ? json['id'] : 0,
      title: json['title']?.toString() ?? '',
      companyName: json['company_name']?.toString() ?? '',
      location: json['location']?.toString() ?? '',
      address: json['address']?.toString() ?? '',
      rentPrice: json['rent_price'] is int ? json['rent_price'] : int.tryParse(json['rent_price']?.toString() ?? '0') ?? 0,
      priceDisplay: json['price_display']?.toString() ?? '',
      bedrooms: json['bedrooms'] is int ? json['bedrooms'] : int.tryParse(json['bedrooms']?.toString() ?? '0') ?? 0,
      bathrooms: json['bathrooms'] is int ? json['bathrooms'] : int.tryParse(json['bathrooms']?.toString() ?? '1') ?? 1,
      parking: json['parking']?.toString() ?? 'Check source',
      petPolicy: json['pet_policy']?.toString() ?? 'Check source',
      amenities: json['amenities']?.toString() ?? 'Check source',
      description: json['description']?.toString() ?? '',
      imageUrl: json['image_url']?.toString() ?? '',
      sourceUrl: json['source_url']?.toString() ?? '',
      availability: json['availability']?.toString() ?? 'Check source',
      sourceType: json['source_type']?.toString() ?? '',
      fetchedAt: json['fetched_at']?.toString() ?? '',
    );
  }

  String get displayPrice {
    if (priceDisplay.isNotEmpty) return priceDisplay;
    if (rentPrice > 0) return '\$${rentPrice.toString()}/month';
    return 'See original listing';
  }
}
