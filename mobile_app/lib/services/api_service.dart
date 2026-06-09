import 'dart:convert';
import 'package:flutter/foundation.dart';
import 'package:http/http.dart' as http;
import '../models/property.dart';

class ApiService {
  static String get baseUrl {
    const envUrl = String.fromEnvironment('API_BASE_URL');
    if (envUrl.isNotEmpty) return envUrl;
    return kIsWeb ? 'http://127.0.0.1:5000' : 'http://10.0.2.2:5000';
  }

  Future<List<Property>> fetchProperties({
    String q = '',
    String maxPrice = '',
    String bedrooms = '',
  }) async {
    final params = <String, String>{};
    if (q.isNotEmpty) params['q'] = q;
    if (maxPrice.isNotEmpty) params['max_price'] = maxPrice;
    if (bedrooms.isNotEmpty) params['bedrooms'] = bedrooms;

    final uri = Uri.parse('$baseUrl/api/properties').replace(queryParameters: params);
    final response = await http.get(uri);

    if (response.statusCode == 200) {
      final decoded = jsonDecode(response.body);
      final List results = decoded is List ? decoded : decoded['results'] ?? [];
      return results.map((item) => Property.fromJson(item)).toList();
    }
    throw Exception('Failed to load properties');
  }

  Future<List<Property>> liveSearchProperties({
    String q = '',
    String maxPrice = '',
    String bedrooms = '',
    bool force = false,
  }) async {
    final params = <String, String>{};
    if (q.isNotEmpty) params['q'] = q;
    if (maxPrice.isNotEmpty) params['max_price'] = maxPrice;
    if (bedrooms.isNotEmpty) params['bedrooms'] = bedrooms;
    if (force) params['force'] = 'true';

    final uri = Uri.parse('$baseUrl/api/live-search').replace(queryParameters: params);
    final response = await http.get(uri);

    if (response.statusCode == 200) {
      final decoded = jsonDecode(response.body);
      final List results = decoded['results'] ?? [];
      return results.map((item) => Property.fromJson(item)).toList();
    }
    throw Exception('Failed to live search properties');
  }

  Future<Map<String, dynamic>> askAssistant(String question) async {
    final response = await http.post(
      Uri.parse('$baseUrl/api/chat'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({'question': question}),
    );
    if (response.statusCode == 200) return jsonDecode(response.body);
    throw Exception('Assistant request failed');
  }

  Future<Map<String, dynamic>> askLiveAssistant(String question) async {
    final response = await http.post(
      Uri.parse('$baseUrl/api/live-chat'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({'question': question}),
    );
    if (response.statusCode == 200) return jsonDecode(response.body);
    throw Exception('Live assistant request failed');
  }

  Future<void> importFetchedListings() async {
    final response = await http.post(Uri.parse('$baseUrl/api/fetch/import'));
    if (response.statusCode >= 400) throw Exception('Import failed');
  }
}
