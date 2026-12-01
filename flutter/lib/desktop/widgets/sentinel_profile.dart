// Sentinel Support: the technician's profile (name and picture) that the customer sees in the
// "wants to connect" dialog. Stored as local options; read by the Rust client when it logs in to
// the customer (src/client.rs). Without a name, the Windows/Microsoft account's full name is used.
import 'dart:convert';
import 'dart:io';

import 'package:file_picker/file_picker.dart';
import 'package:flutter/material.dart';
import 'package:flutter_hbb/common.dart';
import 'package:flutter_hbb/models/platform_model.dart';
import 'package:get/get.dart';
import 'package:image/image.dart' as img;

/// Version shown to people; keep in sync with SENTINEL_VERSION in libs/hbb_common/src/config.rs.
const kSentinelVersion = '1.0.0';
const kSentinelOptDisplayName = 'sentinel-display-name';
const kSentinelOptAvatar = 'sentinel-avatar';
// Secret technician key: our server only lets PCs that send it start a connection.
const kSentinelOptTechKey = 'sentinel-technician-key';

/// Avatars travel inside the login request, which the customer side caps at 128 KiB before
/// authorization, so the picture is cropped to a small square PNG.
const _kAvatarSize = 128;

class SentinelProfileEditor extends StatefulWidget {
  const SentinelProfileEditor({Key? key}) : super(key: key);

  @override
  State<SentinelProfileEditor> createState() => _SentinelProfileEditorState();
}

class _SentinelProfileEditorState extends State<SentinelProfileEditor> {
  final _nameController = TextEditingController();
  final _techKeyController = TextEditingController();
  bool _hasTechKey = false;
  String _avatar = '';
  String _status = '';

  @override
  void initState() {
    super.initState();
    _nameController.text =
        bind.mainGetLocalOption(key: kSentinelOptDisplayName).trim();
    _avatar = bind.mainGetLocalOption(key: kSentinelOptAvatar).trim();
    _hasTechKey =
        bind.mainGetLocalOption(key: kSentinelOptTechKey).trim().isNotEmpty;
  }

  @override
  void dispose() {
    _nameController.dispose();
    _techKeyController.dispose();
    super.dispose();
  }

  Future<void> _saveName() async {
    final name = _nameController.text.trim();
    await bind.mainSetLocalOption(key: kSentinelOptDisplayName, value: name);
    setState(() => _status = name.isEmpty
        ? 'Name cleared: your Windows account name is used.'
        : 'Saved. Customers will see "$name".');
  }

  Future<void> _saveTechKey() async {
    final k = _techKeyController.text.trim();
    await bind.mainSetLocalOption(key: kSentinelOptTechKey, value: k);
    _techKeyController.clear();
    setState(() {
      _hasTechKey = k.isNotEmpty;
      _status = k.isEmpty
          ? 'Technician key removed: this PC can no longer start connections.'
          : 'Technician key saved: this PC may start connections.';
    });
  }

  Future<void> _pickAvatar() async {
    final result = await FilePicker.platform.pickFiles(
      type: FileType.custom,
      allowedExtensions: ['png', 'jpg', 'jpeg', 'bmp', 'gif', 'webp'],
      lockParentWindow: true,
    );
    final path = result?.files.single.path;
    if (path == null) return;
    try {
      final decoded = img.decodeImage(await File(path).readAsBytes());
      if (decoded == null) {
        setState(() => _status = 'That file is not a picture we can read.');
        return;
      }
      final square = img.copyResizeCropSquare(decoded, size: _kAvatarSize);
      final dataUri =
          'data:image/png;base64,${base64Encode(img.encodePng(square))}';
      await bind.mainSetLocalOption(key: kSentinelOptAvatar, value: dataUri);
      setState(() {
        _avatar = dataUri;
        _status = 'Picture saved.';
      });
    } catch (e) {
      setState(() => _status = 'Could not use that picture: $e');
    }
  }

  Future<void> _removeAvatar() async {
    await bind.mainSetLocalOption(key: kSentinelOptAvatar, value: '');
    setState(() {
      _avatar = '';
      _status = 'Picture removed.';
    });
  }

  @override
  Widget build(BuildContext context) {
    final fallback = Container(
      width: 64,
      height: 64,
      decoration: BoxDecoration(
        shape: BoxShape.circle,
        border: Border.all(color: MyTheme.accent, width: 1.5),
      ),
      child: Icon(Icons.person, size: 36, color: MyTheme.accent),
    );
    return Padding(
      padding: const EdgeInsets.fromLTRB(16, 0, 16, 12),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            'This is what the customer sees when you ask to connect.',
            style: Theme.of(context).textTheme.bodySmall,
          ),
          const SizedBox(height: 12),
          Row(
            crossAxisAlignment: CrossAxisAlignment.center,
            children: [
              buildAvatarWidget(avatar: _avatar, size: 64, fallback: fallback) ??
                  fallback,
              const SizedBox(width: 16),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    TextField(
                      controller: _nameController,
                      maxLength: 40,
                      decoration: const InputDecoration(
                        hintText: 'Your name (empty = Windows account name)',
                        counterText: '',
                      ),
                      onSubmitted: (_) => _saveName(),
                    ),
                    const SizedBox(height: 8),
                    Wrap(
                      spacing: 8,
                      runSpacing: 8,
                      children: [
                        ElevatedButton(
                            onPressed: _saveName,
                            child: const Text('Save name')),
                        OutlinedButton(
                            onPressed: _pickAvatar,
                            child: const Text('Choose picture')),
                        if (_avatar.isNotEmpty)
                          OutlinedButton(
                              onPressed: _removeAvatar,
                              child: const Text('Remove picture')),
                      ],
                    ),
                  ],
                ),
              ),
            ],
          ),
          const SizedBox(height: 16),
          Text(
            _hasTechKey
                ? 'Technician key: set. This PC may start connections.'
                : 'Technician key: not set. Only technicians need one; customers do not.',
            style: Theme.of(context).textTheme.bodySmall?.copyWith(
                color: _hasTechKey ? MyTheme.sentinelMint : null),
          ),
          const SizedBox(height: 8),
          Row(
            children: [
              Expanded(
                child: TextField(
                  controller: _techKeyController,
                  obscureText: true,
                  enableSuggestions: false,
                  autocorrect: false,
                  decoration: InputDecoration(
                    hintText: _hasTechKey
                        ? 'Paste a new key to replace it'
                        : 'Paste your technician key',
                  ),
                  onSubmitted: (_) => _saveTechKey(),
                ),
              ),
              const SizedBox(width: 8),
              ElevatedButton(
                  onPressed: _saveTechKey, child: const Text('Save key')),
            ],
          ),
          if (_status.isNotEmpty)
            Text(_status, style: Theme.of(context).textTheme.bodySmall)
                .marginOnly(top: 8),
        ],
      ),
    );
  }
}
