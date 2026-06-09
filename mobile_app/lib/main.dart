import 'package:flutter/material.dart';
import 'screens/home_screen.dart';
void main() => runApp(const PropertyRentalApp());
class PropertyRentalApp extends StatelessWidget { const PropertyRentalApp({super.key}); @override Widget build(BuildContext context){ return MaterialApp(title:'Property Rental Assistant',debugShowCheckedModeBanner:false,theme:ThemeData(colorScheme:ColorScheme.fromSeed(seedColor:const Color(0xFF2563EB)),useMaterial3:true,scaffoldBackgroundColor:const Color(0xFFF8FAFC)),home:const HomeScreen());}}
