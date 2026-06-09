import 'package:flutter/material.dart';
import '../models/property.dart';
import '../services/api_service.dart';
import 'property_detail_screen.dart';

class PropertyListScreen extends StatefulWidget {
  const PropertyListScreen({super.key});

  @override
  State<PropertyListScreen> createState() => _PropertyListScreenState();
}

class _PropertyListScreenState extends State<PropertyListScreen> {
  final api = ApiService();
  final searchController = TextEditingController();
  final maxPriceController = TextEditingController();
  String bedrooms = '';
  bool liveMode = true;
  late Future<List<Property>> futureProperties;

  @override
  void initState() {
    super.initState();
    futureProperties = api.liveSearchProperties();
  }

  void runSearch({bool force = false}) {
    setState(() {
      futureProperties = liveMode
          ? api.liveSearchProperties(
              q: searchController.text,
              maxPrice: maxPriceController.text,
              bedrooms: bedrooms,
              force: force,
            )
          : api.fetchProperties(
              q: searchController.text,
              maxPrice: maxPriceController.text,
              bedrooms: bedrooms,
            );
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: CustomScrollView(
        slivers: [
          SliverAppBar.large(
            pinned: true,
            title: const Text('Live Regina Rentals'),
            backgroundColor: const Color(0xFF2563EB),
            foregroundColor: Colors.white,
          ),
          SliverToBoxAdapter(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: _filterCard(),
            ),
          ),
          FutureBuilder<List<Property>>(
            future: futureProperties,
            builder: (context, snapshot) {
              if (snapshot.hasError) {
                return SliverFillRemaining(
                  child: Center(
                    child: Padding(
                      padding: const EdgeInsets.all(20),
                      child: Text('Could not load listings. Make sure Flask backend is running.\n\n${snapshot.error}'),
                    ),
                  ),
                );
              }
              if (!snapshot.hasData) {
                return const SliverFillRemaining(
                  child: Center(child: CircularProgressIndicator()),
                );
              }
              final properties = snapshot.data!;
              if (properties.isEmpty) {
                return const SliverFillRemaining(
                  child: Center(child: Text('No live listings found. Try a broader search.')),
                );
              }
              return SliverList.builder(
                itemCount: properties.length,
                itemBuilder: (context, index) => _propertyCard(properties[index]),
              );
            },
          ),
        ],
      ),
    );
  }

  Widget _filterCard() {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          children: [
            SwitchListTile(
              value: liveMode,
              title: const Text('Reactive live search'),
              subtitle: const Text('Search company websites when you search'),
              onChanged: (value) {
                setState(() => liveMode = value);
                runSearch();
              },
            ),
            TextField(
              controller: searchController,
              decoration: const InputDecoration(
                prefixIcon: Icon(Icons.search),
                labelText: 'Search location, company, amenity',
                border: OutlineInputBorder(),
              ),
            ),
            const SizedBox(height: 10),
            Row(
              children: [
                Expanded(
                  child: TextField(
                    controller: maxPriceController,
                    keyboardType: TextInputType.number,
                    decoration: const InputDecoration(
                      labelText: 'Max rent',
                      border: OutlineInputBorder(),
                    ),
                  ),
                ),
                const SizedBox(width: 10),
                Expanded(
                  child: DropdownButtonFormField<String>(
                    value: bedrooms,
                    decoration: const InputDecoration(
                      labelText: 'Bedrooms',
                      border: OutlineInputBorder(),
                    ),
                    items: const [
                      DropdownMenuItem(value: '', child: Text('Any')),
                      DropdownMenuItem(value: '0', child: Text('Bachelor')),
                      DropdownMenuItem(value: '1', child: Text('1 Bed')),
                      DropdownMenuItem(value: '2', child: Text('2 Bed')),
                      DropdownMenuItem(value: '3', child: Text('3 Bed')),
                    ],
                    onChanged: (value) => bedrooms = value ?? '',
                  ),
                ),
              ],
            ),
            const SizedBox(height: 10),
            SizedBox(
              width: double.infinity,
              child: FilledButton.icon(
                onPressed: () => runSearch(),
                icon: const Icon(Icons.travel_explore),
                label: Text(liveMode ? 'Search Live Listings' : 'Search Stored Listings'),
              ),
            ),
            if (liveMode)
              SizedBox(
                width: double.infinity,
                child: OutlinedButton.icon(
                  onPressed: () => runSearch(force: true),
                  icon: const Icon(Icons.refresh),
                  label: const Text('Force Refresh Sources'),
                ),
              ),
          ],
        ),
      ),
    );
  }

  Widget _propertyCard(Property property) {
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
      child: Card(
        clipBehavior: Clip.antiAlias,
        child: InkWell(
          onTap: () => Navigator.push(
            context,
            MaterialPageRoute(builder: (_) => PropertyDetailScreen(property: property)),
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Image.network(
                property.imageUrl,
                height: 180,
                width: double.infinity,
                fit: BoxFit.cover,
                errorBuilder: (_, __, ___) => Container(
                  height: 180,
                  color: Colors.blueGrey.shade100,
                  child: const Center(child: Icon(Icons.apartment, size: 48)),
                ),
              ),
              Padding(
                padding: const EdgeInsets.all(14),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      property.displayPrice,
                      style: Theme.of(context).textTheme.titleLarge?.copyWith(
                            color: const Color(0xFF2563EB),
                            fontWeight: FontWeight.bold,
                          ),
                    ),
                    const SizedBox(height: 4),
                    Text(property.title, style: Theme.of(context).textTheme.titleMedium),
                    const SizedBox(height: 8),
                    Text('${property.location} • ${property.bedrooms} bed • ${property.bathrooms} bath'),
                    const SizedBox(height: 6),
                    Wrap(
                      spacing: 6,
                      children: [
                        Chip(label: Text(property.companyName)),
                        Chip(label: Text(property.availability)),
                        if (property.sourceType.isNotEmpty) Chip(label: Text(property.sourceType)),
                      ],
                    ),
                  ],
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
