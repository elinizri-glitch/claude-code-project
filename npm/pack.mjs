import {NodeIO} from '@gltf-transform/core'; import {ALL_EXTENSIONS,EXTMeshoptCompression} from '@gltf-transform/extensions'; import {reorder,quantize,prune} from '@gltf-transform/functions'; import {MeshoptEncoder,MeshoptDecoder} from 'meshoptimizer';
await MeshoptEncoder.ready; const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.encoder':MeshoptEncoder,'meshopt.decoder':MeshoptDecoder});
const d=await io.read(process.argv[2]);
await d.transform(reorder({encoder:MeshoptEncoder}),quantize({quantizePosition:16,quantizeNormal:10,quantizeTexcoord:16,quantizationVolume:'mesh'}));
d.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({method:EXTMeshoptCompression.EncoderMethod.FILTER});
await io.write(process.argv[3],d);
