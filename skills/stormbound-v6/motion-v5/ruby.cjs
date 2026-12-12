const fs=require('fs'),{DefaultRubyVM}=require('./runtime/node_modules/@ruby/wasm-wasi/dist/cjs/node.js');
(async()=>{
 const mod=await WebAssembly.compile(fs.readFileSync('./runtime/node_modules/@ruby/4.0-wasm-wasi/dist/ruby+stdlib.wasm'));
 const {vm}=await DefaultRubyVM(mod);
 console.log(vm.eval('RUBY_VERSION').toString());
 fs.writeFileSync('ruby.dat',vm.eval(fs.readFileSync('motion.rb','utf8')).toString()+'\n')
})()
