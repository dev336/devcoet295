import 'package:flutter/material.dart';
import '../services/api_service.dart';

class AssistantScreen extends StatefulWidget {
  const AssistantScreen({super.key});

  @override
  State<AssistantScreen> createState() => _AssistantScreenState();
}

class _AssistantScreenState extends State<AssistantScreen> {
  final api = ApiService();
  final controller = TextEditingController();
  final List<Map<String, String>> messages = [
    {
      'role': 'assistant',
      'text': 'Hi! Ask me for a rental. I will search live company websites first, then rank the best matches.',
    }
  ];
  bool loading = false;

  Future<void> send() async {
    final question = controller.text.trim();
    if (question.isEmpty) return;

    setState(() {
      messages.add({'role': 'user', 'text': question});
      messages.add({'role': 'assistant', 'text': 'Searching live sources...'});
      loading = true;
      controller.clear();
    });

    try {
      final result = await api.askLiveAssistant(question);
      final answer = result['assistant']?['answer']?.toString() ?? 'No answer returned.';
      setState(() {
        messages.removeLast();
        messages.add({'role': 'assistant', 'text': answer});
      });
    } catch (e) {
      setState(() {
        messages.removeLast();
        messages.add({
          'role': 'assistant',
          'text': 'Could not connect to the live assistant. Make sure the Flask backend is running.\n\n$e',
        });
      });
    } finally {
      setState(() => loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Live Rental Assistant'),
        backgroundColor: const Color(0xFF2563EB),
        foregroundColor: Colors.white,
      ),
      body: Column(
        children: [
          Expanded(
            child: ListView.builder(
              padding: const EdgeInsets.all(16),
              itemCount: messages.length,
              itemBuilder: (context, index) {
                final msg = messages[index];
                final isUser = msg['role'] == 'user';
                return Align(
                  alignment: isUser ? Alignment.centerRight : Alignment.centerLeft,
                  child: Container(
                    margin: const EdgeInsets.symmetric(vertical: 6),
                    padding: const EdgeInsets.all(13),
                    constraints: const BoxConstraints(maxWidth: 330),
                    decoration: BoxDecoration(
                      color: isUser ? const Color(0xFFDBEAFE) : Colors.white,
                      borderRadius: BorderRadius.circular(18),
                      boxShadow: [BoxShadow(color: Colors.black.withOpacity(.05), blurRadius: 10)],
                    ),
                    child: Text(msg['text'] ?? ''),
                  ),
                );
              },
            ),
          ),
          SafeArea(
            child: Padding(
              padding: const EdgeInsets.all(12),
              child: Row(
                children: [
                  Expanded(
                    child: TextField(
                      controller: controller,
                      decoration: const InputDecoration(
                        hintText: 'Find 2 bedroom under $1600 with parking...',
                        border: OutlineInputBorder(),
                      ),
                      onSubmitted: (_) => send(),
                    ),
                  ),
                  const SizedBox(width: 8),
                  FilledButton(
                    onPressed: loading ? null : send,
                    child: const Icon(Icons.send),
                  ),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }
}
