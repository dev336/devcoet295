import 'package:flutter/material.dart';
import 'property_list_screen.dart';
import 'assistant_screen.dart';
class HomeScreen extends StatefulWidget{const HomeScreen({super.key});@override State<HomeScreen> createState()=>_HomeScreenState();}
class _HomeScreenState extends State<HomeScreen>{int index=0; final screens=const[PropertyListScreen(),AssistantScreen()]; @override Widget build(BuildContext context)=>Scaffold(body:screens[index],bottomNavigationBar:NavigationBar(selectedIndex:index,onDestinationSelected:(v)=>setState(()=>index=v),destinations:const[NavigationDestination(icon:Icon(Icons.apartment),label:'Listings'),NavigationDestination(icon:Icon(Icons.smart_toy),label:'Assistant')],));}
